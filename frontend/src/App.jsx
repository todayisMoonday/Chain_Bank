import React, { useState, useEffect } from "react";
import * as XLSX from "xlsx"; // ✅ 엑셀 읽기용
import UserForm from "./components/UserForm";
import ConsentButton from "./components/ConsentButton";
import VerificationDemo from "./components/VerificationDemo";
import "./App.css";

// ✅ 문자열 금액을 숫자(원 단위)로 변환
const parseAmount = (value) => {
  if (!value || value === "0") return 0;
  const num = parseFloat(value.replace(/[^0-9.]/g, ""));
  if (value.includes("억원")) return num * 100_000_000;
  if (value.includes("천만원")) return num * 10_000_000;
  if (value.includes("백만원")) return num * 1_000_000;
  if (value.includes("만원")) return num * 10_000;
  return num; // 단위 없는 숫자
};

// ✅ 숫자를 보기 좋은 단위로 변환 (출력용)
const formatAmount = (num) => {
  if (!num) return "0원";
  if (num >= 100_000_000) return `${(num / 100_000_000).toFixed(1)}억원`;
  if (num >= 10_000_000) return `${(num / 10_000_000).toFixed(1)}천만원`;
  if (num >= 1_000_000) return `${(num / 1_000_000).toFixed(0)}백만원`;
  return `${(num / 10_000).toFixed(0)}만원`;
};

const App = () => {
  const [userId, setUserId] = useState(null);
  const [recommendations, setRecommendations] = useState([]);

  // ✅ 엑셀 데이터 저장용
  const [excelData, setExcelData] = useState([]);

  // ✅ 모달 상태 추가
  const [selectedProduct, setSelectedProduct] = useState(null); // ✅ 추가

  // ✅ 엑셀 파일 불러오기
  useEffect(() => {
    const fetchExcelData = async () => {
      try {
        const response = await fetch("/data/J_DUG - 종합 데이터.xlsx");
        const arrayBuffer = await response.arrayBuffer();
        const workbook = XLSX.read(arrayBuffer, { type: "array" });
        const sheet = workbook.Sheets[workbook.SheetNames[0]];
        const jsonData = XLSX.utils.sheet_to_json(sheet);
        setExcelData(jsonData);
      } catch (error) {
        console.error("엑셀 데이터 불러오기 오류:", error);
      }
    };
    fetchExcelData();
  }, []);

  // ✅ 상품 전체 정보 가져오기
  const getProductDetails = (productName) => {
    return excelData.find((row) => row["상품명"] === productName) || null;
  };

  // ✅ 클릭 시 모달 열기
  const openModal = (rec) => {
    const productDetails = getProductDetails(rec.상품명);
    if (productDetails) {
      const minAmount = parseAmount(productDetails["가입최소금액"]);
      const maxAmount = parseAmount(productDetails["가입최대금액"]);

      // ✅ 최소금액이 최대금액보다 크면 보정
      const correctedMax = maxAmount < minAmount ? minAmount : maxAmount;

      // ✅ 보정된 금액 저장
      setSelectedProduct({
        ...productDetails,
        parsedMin: minAmount,
        parsedMax: correctedMax,
      });
    }
  };

  // ✅ 모달 닫기
  const closeModal = () => {
    setSelectedProduct(null);
  };

  return (
    <div className="app-container">
      <div className="content-wrapper">
        {/* 헤더 */}
        <header className="app-header">
          <div className="header-icon">💰</div>
          <h1 className="app-title">금융상품 추천 서비스</h1>
          <p className="app-subtitle">AI 기반 맞춤형 예·적금 상품을 추천해드립니다</p>
        </header>

        {/* 사용자 입력 + 추천 */}
        <UserForm
          onUserCreated={(id) => setUserId(id)}
          onRecommendations={(recs) => setRecommendations(recs)}
        />

        {/* 추천 결과 표시 */}
        {recommendations.length > 0 && (
          <div className="recommendations-section">
            <div className="section-header">
              <span className="section-icon">📈</span>
              <h2>맞춤 추천 결과</h2>
            </div>

            <div className="recommendations-list">
              {recommendations.map((rec, index) => (
                <div key={index}>
                  {/* ✅ 클릭으로 모달 열기 */}
                  <div
                    className="recommendation-card"
                    onClick={() => openModal(rec)} // ✅ 변경
                    style={{ cursor: "pointer" }}
                  >
                    <div className="recommendation-content">
                      <div className="rank-badge">{index + 1}</div>
                      <div className="recommendation-info">
                        <h3>{rec.상품명}</h3>
                        <p>{rec.은행명}</p>
                      </div>
                    </div>

                    <div className="recommendation-score">
                      <div className="score-label">추천 점수</div>
                      <div className="score-value">
                        {(rec.pred_score).toFixed(0)}점
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* 원래 있던 구조 유지 */}
        <div className="app-container">
          <div className="content-wrapper">
            {userId && (
              <>
                <ConsentButton userId={userId} />
                <VerificationDemo userId={userId} />
              </>
            )}
          </div>
        </div>

        {/* ✅ 모달 추가 */}
        {selectedProduct && (
          <div 
          className={`modal-overlay ${selectedProduct ? 'show' : ''}`} 
          onClick={closeModal}
          >
            <div
              className="modal-content"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="modal-inner">
                <h2>{selectedProduct["상품명"]}</h2>
                <h3>은행명</h3>
                <p>{selectedProduct["은행명"]}</p>

                <h3>상품특징</h3>
                <p>{selectedProduct["상품설명"]}</p>

                <h3>가입대상</h3>
                <p>가입대상고객: {selectedProduct["가입대상고객_조건"] || "-"}</p>
                <p>가입제한고객: {selectedProduct["가입제한_조건"] || "제한없음"}</p>


                <h3>기본금리</h3>
                <p>{selectedProduct["기본금리"]}%</p>

                <h3>우대금리</h3>
                <ul>
                  {[
                    "주거래우대",
                    "첫거래우대",
                    "나이우대",
                    "군필우대",
                    "자동이체우대",
                    "이벤트우대",
                    "개인/법인사업자우대",
                  ]
                    .filter((field) => selectedProduct[field])
                    .map((field) => (
                      <li key={field}>
                        {field}: {selectedProduct[field]}%
                      </li>
                    ))}
                </ul>
                <button onClick={closeModal}>닫기</button>
              </div>
            </div>
          </div>
        )}

        {/* 푸터 */}
        <footer className="app-footer">
          <p>© 2025 금융상품 추천 서비스. 안전한 금융 데이터 관리</p>
        </footer>
      </div>
    </div>
  );
};

export default App;
