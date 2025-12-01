import React, { useState } from "react";
import { giveConsent } from "../api/api";
import "./ConsentButton.css";

const ConsentButton = ({ userId }) => {
  const [consentGiven, setConsentGiven] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleConsent = async () => {
    if (!userId) {
      alert("사용자가 먼저 생성되어야 합니다.");
      return;
    }

    setLoading(true);
    try {
      const res = await giveConsent(userId);
      setConsentGiven(true);
      alert("동의가 완료되었습니다. 거래내역이 저장되었습니다!");
      console.log("Consent Response:", res);
    } catch (err) {
      console.error(err);
      alert("동의 처리 중 오류가 발생했습니다.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="consent-container">
      <div className="section-header">
        <span className="section-icon">🛡️</span>
        <h2>정보 제공 동의</h2>
      </div>
      
      <p className="consent-description">
        동의 시 거래내역은 머클트리로 해시 처리되어 블록체인에 저장되며, 이를 통해 데이터의 무결성과 신뢰성이 보장됩니다.
      </p>
      
      <button
        onClick={handleConsent}
        disabled={loading || consentGiven}
        className={`consent-button ${consentGiven ? 'consent-completed' : ''}`}
      >
        {consentGiven ? (
          <span className="consent-completed-text">
            ✓ 동의 완료
          </span>
        ) : loading ? (
          "처리 중..."
        ) : (
          "동의하기"
        )}
      </button>
    </div>
  );
};

export default ConsentButton;