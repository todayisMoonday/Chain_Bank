<img width="931" height="803" alt="1" src="https://github.com/user-attachments/assets/a29b8385-340c-4fa7-b5ca-88e0d11d2479" />
<img width="932" height="531" alt="2" src="https://github.com/user-attachments/assets/b9e05e0b-d70d-4c3b-9bae-a3c59dc1373d" />

# 💰 금융상품 추천 시스템

사용자의 기본 정보를 입력받아 적합한 **예적금 금융상품**을 추천하는 시스템입니다.  
사용자의 거래내역 동의 여부에 따라 데이터를 DB에 저장하고, 머신러닝 모델을 활용하여 개인 맞춤형 추천을 제공합니다.  

---

## 📌 주요 기능
- 사용자 기본 정보 입력 (나이, 성별, 목표 금액 등)
- 금융 상품 추천 결과 반환
- 거래내역 동의 시 데이터 저장 및 블록체인 저장
- 머신러닝 기반 추천 모델 활용

---

## ⚙️ 설치 및 실행 방법

### 1. Blockchain
1. network 생성
    ```wsl
    sudo ./network.sh up createChannel -ca
    ```

### 2. Backend (FastAPI)
1. 가상환경 생성 및 활성화
   ```bash
   python -m venv .venv
   source .venv/Scripts/activate   # (Windows PowerShell)
   source .venv/bin/activate       # (Mac/Linux)
   ```
2. 패키지 설치
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
3. 서버 실행
   ```bash
   uvicorn app.main:app --reload
   ```
   → 기본 실행 주소: `http://127.0.0.1:8000`

---

### 3. Frontend (React + Vite)
1. 패키지 설치
   ```bash
   cd frontend
   npm install
   ```
2. 개발 서버 실행
   ```bash
   npm run dev
   ```
   → 기본 실행 주소: `http://localhost:5173`

---

## 📂 프로젝트 구조

```
/backend
    /app
        /api
            users.py          # 사용자 동의 시 거래내역을 DB에 저장하고  
                              # 머클트리를 생성하여 블록체인에 저장장
            recommend.py      # 사용자 정보 입력 + 추천 상품 반환
        /blockchain
            config.yaml       # 환경설정
            fabric_client.py  # 블록체인 FastAPI 연동 (powershell 기준)
        /ml
            model_loader.py   # 학습된 모델 불러오기
            train_scripts.py  # 모델 학습 및 적합도 설정
        /utils
            merkle.py         # 머클 트리 루트 계산
        config.py             # 데이터 및 모델 경로 설정
        db.py                 # DB 연결 설정
        init_db.py            # 초기 DB 생성 스크립트
        main.py               # FastAPI 라우터 등록
        models.py             # DB 테이블 정의
        schemas.py            # Pydantic 스키마 정의
    .env                      # DB 연결 환경 변수
    requirements.txt          # Python 패키지 종속성

/data
    bank_transactions.csv     # 거래내역 데이터
    J_DUG - 종합 데이터.xlsx  # 사용자 + 은행 상품 데이터

/frontend
    node_modules/
    public/
    src/
        api/
            api.js            # 백엔드 API 연동
        components/
            UserForm.jsx      # 사용자 입력 + 추천 결과 화면
            ConsentButton.jsx # 동의 버튼 UI
        App.jsx               # 주요 컴포넌트 실행
        main.jsx
    .gitignore
    package.json
    vite.config.js

/model
    예적금추천모델.pkl        # 학습된 추천 모델
```

---

## 🧠 기술 스택
- **Backend**: Python, FastAPI, SQLAlchemy, Pydantic  
- **Frontend**: React (Vite), Axios  
- **ML**: Scikit-learn, SentenceTransformers, PyTorch  
- **Database**: PostgreSQL (또는 SQLite 설정 가능)
- **Blockchain**: Hyperleder Fabric

---

## 🚀 실행 흐름
1. 사용자가 **프론트엔드(UserForm)** 에서 정보를 입력  
2. **백엔드(recommend.py)** → 모델 불러오기 → 추천 결과 생성  
3. 추천 결과를 **프론트엔드 화면**에 표시  
4. 사용자가 거래내역 동의 시, **users.py** 를 통해 DB에 저장하고 블록체인에 머클 트리를 저장

---

## 📌 향후 개선 사항
- 추천 모델 고도화 (사용자 맞춤도 강화)
- UI/UX 개선 (추천 결과 시각화)
- 사용자 인증 및 보안 강화
- 실시간 데이터 업데이트 기능 추가
