import axios from "axios";

// 백엔드 서버 주소 (FastAPI 실행 중이어야 함)
const API_BASE_URL = "http://127.0.0.1:8000";

// 공통 axios 인스턴스
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// ==============================
// API 함수들
// ==============================

// 1. 사용자 정보 제출 + 추천 받기
export const createUserAndRecommend = async (userData) => {
  const res = await api.post("/recommend", userData);
  return res.data; // { user_id, recommendations }
};

// 2. 동의하기
export const giveConsent = async (userId) => {
  const res = await api.post(`/users/${userId}/consent`);
  return res.data;
};

// 3. 무결성 검증 API 호출
export const verifyIntegrity = async (userId) => {
  const response = await api.post(`/users/${userId}/verify`);
  return response.data;
};

export default api;