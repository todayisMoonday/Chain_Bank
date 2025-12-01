// frontend/src/components/VerificationDemo.jsx (신규 파일)
import React, { useState } from "react";
import { verifyIntegrity } from "../api/api"; // 3번에서 추가
import "./VerificationDemo.css"; // 4번에서 추가

const VerificationDemo = ({ userId }) => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleVerify = async () => {
    setLoading(true);
    setResult(null);
    try {
      const res = await verifyIntegrity(userId);
      setResult(res);
    } catch (err) {
      console.error(err);
      alert("검증 중 오류 발생: " + err.message);
      setResult({ integrity: "error" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="verification-container">
      <div className="section-header">
        <span className="section-icon">🔍</span>
        <h2>데이터 무결성 검증 (해커 시뮬레이션)</h2>
      </div>
      <p>
        DB가 해킹당한 상황을 시뮬레이션할 수 있습니다.
        <br />
        (1) 검증 실행 → (2) pgAdmin에서 데이터 변경 → (3) 재검증 실행
      </p>

      <button
        onClick={handleVerify}
        disabled={loading}
        className="verify-button"
      >
        {loading ? "검증 중..." : "[무결성 검증] 실행"}
      </button>

      {result && (
        <div className={`result-box ${
            result.integrity === true ? 'verified' : 
            result.integrity === false ? 'tampered' : 'error'
        }`}>
          {result.integrity === true && (
            <h3>✅ 검증 완료: 데이터가 안전합니다.</h3>
          )}
          {result.integrity === false && (
            <h3>🚨 위변조 탐지: DB 데이터가 원본과 다릅니다!</h3>
          )}
          {result.integrity === "error" && (
            <h3>❌ 검증 오류</h3>
          )}
          
          <div className="hash-comparison">
            <p><strong>현재 DB 데이터 해시:</strong> {result.current_db_root || "N/A"}</p>
            <p><strong>블록체인 원본 해시:</strong> {result.original_blockchain_root || "N/A"}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default VerificationDemo;