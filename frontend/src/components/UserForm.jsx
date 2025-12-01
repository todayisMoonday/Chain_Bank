import React, { useState } from "react";
import { createUserAndRecommend } from "../api/api";
import "./UserForm.css";

const UserForm = ({ onUserCreated, onRecommendations }) => {
  const [form, setForm] = useState({
    name: "",
    age: "",
    gender: "",
    military: false,
    goal_amount: "",
    goal_months: "",
    primary_bank: "",
    used_banks: "",
    job: "",
    has_maturity: false,
    savings_purpose: "",
  });

  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: type === "checkbox" ? checked : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      form.job = Number(form.job);
      const res = await createUserAndRecommend(form);
      onRecommendations(res.recommendations || []);
      onUserCreated(res.user_id);
    } catch (err) {
      console.error(err);
      alert("추천 요청 중 오류가 발생했습니다.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="user-form-container">
      <div className="section-header">
        <span className="section-icon">👤</span>
        <h2>사용자 정보 입력</h2>
      </div>
      
      <form onSubmit={handleSubmit} className="user-form">
        <div className="form-grid">
          <div className="form-group">
            <label>이름</label>
            <input
              name="name"
              placeholder="이름을 입력하세요"
              value={form.name}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>나이</label>
            <input
              name="age"
              type="number"
              placeholder="나이"
              value={form.age}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>성별</label>
            <select
              name="gender"
              value={form.gender}
              onChange={handleChange}
            >
              <option value="">선택하세요</option>
              <option value="male">남성</option>
              <option value="female">여성</option>
            </select>
          </div>

          <div className="form-group">
            <label>직업 코드</label>
            <select 
              name="job" 
              value={form.job} 
              onChange={handleChange}
            >
              <option value="">선택하세요</option>
              <option value="0">개인사업자</option>
              <option value="1">법인사업자</option>
              <option value="2">기타</option>
            </select>
          </div>
        </div>

        <div className="checkbox-group">
          <label className="checkbox-label">
            <input
              type="checkbox"
              name="military"
              checked={form.military}
              onChange={handleChange}
            />
            <span>군필 여부</span>
          </label>

          <label className="checkbox-label">
            <input
              type="checkbox"
              name="has_maturity"
              checked={form.has_maturity}
              onChange={handleChange}
            />
            <span>예/적금 만기 경험</span>
          </label>
        </div>

        <div className="form-grid">
          <div className="form-group">
            <label>🎯 목표 금액 (만원)</label>
            <input
              name="goal_amount"
              type="number"
              placeholder="10000000"
              value={form.goal_amount}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>🎯 목표 기간 (개월)</label>
            <input
              name="goal_months"
              type="number"
              placeholder="12"
              value={form.goal_months}
              onChange={handleChange}
            />
          </div>
        </div>

        <div className="form-grid">
          <div className="form-group">
            <label>🏦 주거래 은행</label>
            <input
              name="primary_bank"
              placeholder="예: KB국민은행"
              value={form.primary_bank}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label>🏦 사용해본 은행</label>
            <input
              name="used_banks"
              placeholder="예: 신한, 우리"
              value={form.used_banks}
              onChange={handleChange}
            />
          </div>
        </div>

        <div className="form-group">
          <label>💼 예적금 목적</label>
          <input
            name="savings_purpose"
            placeholder="예: 내집마련, 결혼자금, 여행경비"
            value={form.savings_purpose}
            onChange={handleChange}
          />
        </div>

        <button type="submit" className="submit-button" disabled={loading}>
          {loading ? "추천 분석 중..." : "맞춤 상품 추천받기"}
        </button>
      </form>
    </div>
  );
};

export default UserForm;