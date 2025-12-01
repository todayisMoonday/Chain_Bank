from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import pandas as pd

from backend.app.db import get_db
from backend.app import models, schemas
from backend.app.ml.model_loader import ModelService

router = APIRouter(prefix="/recommend", tags=["recommend"])

# 서비스 시작 시 모델 로드
model_service = ModelService()

@router.post("/", response_model=dict)
def recommend_products(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # 1. 사용자 정보 DB 저장
    new_user = models.User(
        name=user.name,
        age=user.age,
        gender=user.gender,
        military=user.military,
        goal_amount=user.goal_amount,
        goal_months=user.goal_months,
        primary_bank=user.primary_bank,
        used_banks=user.used_banks,
        job=user.job,
        has_maturity=user.has_maturity,
        savings_purpose=user.savings_purpose,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # 2. 상품 데이터 로드
    df_products = pd.read_excel("data/J_DUG - 종합 데이터.xlsx", engine="openpyxl")
    product_cols = [
        "은행명", "상품명", "기본금리", "계약최소개월", "계약최대개월",
        "가입최소금액", "가입최대금액", "예금입출금방식", "이자계산방법",
        "가입대상고객_조건", "가입제한_조건", "주거래우대", "첫거래우대",
        "나이우대", "군필우대", "자동이체우대", "이벤트우대", "개인/법인사업자우대"
    ]
    df_products = df_products[product_cols].drop_duplicates().reset_index(drop=True)

    # 3. 사용자 정보 + 상품 데이터 결합
    user_dict = {
        "나이": new_user.age,
        "성별": new_user.gender,
        "군필": 1 if new_user.military else 0,
        "목표금액(만원)": new_user.goal_amount,
        "목표기간(개월)": new_user.goal_months,
        "주거래은행": new_user.primary_bank,
        "사용해본은행": new_user.used_banks,
        "직업": new_user.job,
        "예적금만기경험": new_user.has_maturity,
        "예적금목적": new_user.savings_purpose,
    }
    user_df = pd.DataFrame([user_dict] * len(df_products))
    input_df = pd.concat([user_df, df_products], axis=1)

    # 4. 예측
    input_encoded = pd.get_dummies(input_df)
    input_encoded = input_encoded.reindex(columns=model_service.model.feature_names_in_, fill_value=0)
    scores = model_service.model.predict(input_encoded)

    # 5. 결과 정리
    input_df["pred_score"] = scores
    top_products = (
        input_df.sort_values(by="pred_score", ascending=False)
        .head(5)[["은행명", "상품명", "pred_score"]]
        .to_dict(orient="records")
    )

    return {
        "user_id": new_user.id,  # 👉 프론트에서 동의/거래내역 API 호출할 때 사용
        "recommendations": top_products
    }
