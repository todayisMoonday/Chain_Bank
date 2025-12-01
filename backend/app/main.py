from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api import users, recommend

app = FastAPI()

# 라우터 등록
app.include_router(users.router, tags=["users"])
app.include_router(recommend.router, tags=["recommend"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 실제 배포에서는 ["http://localhost:3000"] 같이 제한하는 게 안전
    allow_credentials=True,
    allow_methods=["*"],  # 모든 메서드 허용 (GET, POST, OPTIONS 등)
    allow_headers=["*"],  # 모든 헤더 허용
)

@app.get("/")
async def root():
    return {"status": "ok", "message": "backend up"}
