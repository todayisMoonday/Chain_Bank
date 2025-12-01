from sqlalchemy import Column, Integer, String, Boolean, BigInteger, Date, Text, ForeignKey, TIMESTAMP, func, CHAR
from sqlalchemy.orm import relationship
from .db import Base
import hashlib

# Users 테이블
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(Text, nullable=True)
    age = Column(Integer)
    gender = Column(Text)
    military = Column(Boolean)
    goal_amount = Column(BigInteger)
    goal_months = Column(Integer)
    primary_bank = Column(Text)
    used_banks = Column(Text)
    job = Column(Integer)
    has_maturity = Column(Boolean)
    savings_purpose = Column(Text)
    consent = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # 관계 설정
    transactions = relationship("Transaction", back_populates="user")


# Transactions 테이블
class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    age = Column(Integer)
    tx_date = Column(Date)
    merchant = Column(Text)
    category = Column(Text)
    type = Column(Text)
    amount = Column(BigInteger)
    payload_hash = Column(CHAR(64))
    created_at = Column(TIMESTAMP, server_default=func.now())

    # 관계 설정
    user = relationship("User", back_populates="transactions")
    
    def get_current_payload_string(self):
        """
        [신규 추가]
        'calculate_hash' 함수(users.py)와 동일한 포맷으로
        '현재' DB 값을 문자열로 만듭니다.
        """
        # tx_date는 Date 객체이므로 str()로 변환
        return f"{self.user_id}{self.age}{str(self.tx_date)}{self.merchant}{self.category}{self.type}{self.amount}"

    def get_current_hash(self):
        """
        [신규 추가]
        현재 DB 상태값으로 해시를 '다시' 계산합니다.
        (해커가 amount를 바꿨다면, 이 해시값은 self.payload_hash와 달라집니다)
        """
        payload = self.get_current_payload_string()
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()
