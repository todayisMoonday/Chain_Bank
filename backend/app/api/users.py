from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app import models, schemas
from backend.app.db import get_db
from backend.app.config import DATA_DIR
from backend.app.utils.merkle import build_merkle_root
from backend.app.blockchain.fabric_client import submit_root
import pandas as pd
import hashlib
import os
from typing import List

from backend.app.utils import merkle # 머클 루트 계산기
from backend.app.blockchain import fabric_client # 블록체인 조회기
import json # 2. json 임포트

router = APIRouter(prefix="/users", tags=["users"])

# CSV 파일 경로
CSV_PATH = os.path.join(DATA_DIR, "bank_transactions.csv")

def calculate_hash(row):
    """거래내역을 하나의 문자열로 합쳐 SHA-256 해시 생성"""
    payload = f"{row['사용자ID']}{row['나이']}{row['날짜']}{row['거래처']}{row['카테고리']}{row['구분']}{row['금액']}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


# 동의 API (동의 + 거래내역 저장 + 머클 트리 생성 통합)
@router.post("/{user_id}/consent", response_model=dict)
def give_consent(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        return {"error": "User not found"}

    # 1) 동의 처리
    user.consent = True
    db.commit()
    db.refresh(user)

    # 2) 거래내역 저장
    df = pd.read_csv(CSV_PATH, thousands=",")
    user_tx = df[df["사용자ID"] == user_id]

    if user_tx.empty:
        return {"id": user.id, "consent": user.consent, "message": "Consent updated, but no transactions found."}

    inserted = 0
    for _, row in user_tx.iterrows():
        tx = models.Transaction(
            user_id=user_id,
            age=int(row["나이"]),
            tx_date=row["날짜"],
            merchant=row["거래처"],
            category=row["카테고리"],
            type=row["구분"],
            amount=int(row["금액"]),
            payload_hash=calculate_hash(row),
        )
        db.add(tx)
        inserted += 1

    db.commit()
    
    # 3) 머클 트리 생성
    tx_list = db.query(models.Transaction).filter(
        models.Transaction.user_id == user_id
    ).order_by(models.Transaction.id).all()
    
    payload_hashes = [tx.payload_hash for tx in tx_list]
    merkle_root = build_merkle_root(payload_hashes)
    
    print(f"✅ User {user_id} Merkle Root:", merkle_root)
    
    # 4) ✅ 블록체인에 Merkle Root 저장
    bc_result = submit_root(str(user_id), merkle_root)
    
    # 블록체인 저장 결과 로그 출력
    if bc_result["success"]:
        print(f"🟢 Blockchain submit success for user {user_id}")
    else:
        print(f"🔴 Blockchain submit failed for user {user_id}: {bc_result['stderr']}")

    return {    
        "id": user.id,
        "consent": user.consent,
        "merkle_root": merkle_root,
        "blockchain_status": "success" if bc_result["success"] else "failed",
        "blockchain_stdout": bc_result["stdout"],
        "blockchain_stderr": bc_result["stderr"],
        "message": f"Consent updated, {inserted} transactions inserted, Merkle root submitted to blockchain."
    }
    
## 추가 (verify API 수정됨)
@router.post("/{user_id}/verify", response_model=dict)
def verify_user_data(user_id: int, db: Session = Depends(get_db)):
    """
    현재 DB 데이터의 무결성을 블록체인 원본과 대조하여 검증합니다.
    """
    
    # 1. 현재 DB에서 거래내역을 다시 불러옵니다. (🚨 순서 보장 필수)
    db_transactions = db.query(models.Transaction).filter(
        models.Transaction.user_id == user_id
    ).order_by(models.Transaction.id).all() # 🚨 .order_by(models.Transaction.id) 추가!
    
    if not db_transactions:
        raise HTTPException(status_code=404, detail="거래 내역이 없습니다.")

    # 2. 🚨🚨🚨 [핵심 수정 지점] 🚨🚨🚨
    # "현재 DB 데이터"로 '새로운' 해시 리스트를 '재계산'합니다.
    # (t.payload_hash를 읽는 것이 아니라, t.get_current_hash()를 호출)
    current_payload_hashes = [t.get_current_hash() for t in db_transactions]

    # 3. "현재 해시 리스트"로 '새로운' 머클 루트를 계산합니다.
    current_db_root = merkle.build_merkle_root(current_payload_hashes)

    # 4. 블록체인에 저장된 '원본' 머클 루트를 조회합니다.
    query_result = fabric_client.get_roots(str(user_id))
    
    if not query_result["success"] or not query_result["stdout"]:
        raise HTTPException(status_code=500, detail=f"블록체인 조회 실패: {query_result['stderr']}")

    # 5. 블록체인에서 원본 루트 파싱
    try:
        stored_data = json.loads(query_result["stdout"]) 
        latest_record = stored_data[-1] 
        # (체인코드가 반환하는 JSON의 키 이름이 'merkleRoot'인지 확인하세요)
        original_blockchain_root = latest_record["merkleRoot"] 

    except Exception as e:
        print(f"블록체인 응답 파싱 오류: {e}. Raw: {query_result['stdout']}")
        try:
            # 2차 시도 (단순 문자열 반환 시)
            original_blockchain_root = query_result["stdout"].split('"')[-2]
        except Exception:
             raise HTTPException(status_code=500, detail=f"블록체인 응답 파싱 최종 실패: {query_result['stdout']}")

    # 6. 두 루트를 비교합니다.
    is_intact = (current_db_root == original_blockchain_root)

    return {
        "integrity": is_intact, # False가 되어야 함
        "current_db_root": current_db_root,
        "original_blockchain_root": original_blockchain_root
    }

        
# 단일 사용자 조회
@router.get("/{user_id}", response_model=dict)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        return {"error": "User not found"}
    return {
        "id": user.id,
        "name": user.name,
        "age": user.age,
        "gender": user.gender,
        "consent": user.consent,
        "created_at": user.created_at
    }

# 전체 사용자 조회
@router.get("/", response_model=List[dict])
def get_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return [
        {
            "id": u.id,
            "name": u.name,
            "age": u.age,
            "gender": u.gender,
            "consent": u.consent,
            "created_at": u.created_at
        }
        for u in users
    ]
     

