import math
import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer
from sentence_transformers import util
from torch.cuda import has_half
from backend.app.config import DATA_DIR, MODEL_DIR


# ===============================================
# 1. 데이터 불러오기
# ===============================================
df = pd.read_excel(os.path.join(DATA_DIR, "J_DUG - 종합 데이터.xlsx"), engine="openpyxl")


# ===============================================
# 2. NLP 모델 (KoSimCSE) 로딩
# ===============================================
MODEL_NAME = "BM-K/KoSimCSE-roberta-multitask"
nlp_model = SentenceTransformer(MODEL_NAME)

def get_embedding(text):
    return nlp_model.encode(text, convert_to_tensor=True)

# 예적금 목적과 상품설명 임베딩 미리 계산
df['예적금목적'] = df['예적금목적'].fillna("").astype(str)
df['상품설명'] = df['상품설명'].fillna("").astype(str)

# 목적, 설명 벡터화 (batch 처리)
purpose_embeddings = nlp_model.encode(df['예적금목적'].fillna("").tolist(), batch_size=64, convert_to_tensor=True)
description_embeddings = nlp_model.encode(df['상품설명'].fillna("").tolist(), batch_size=64, convert_to_tensor=True)

# 유사도 계산 후 df에 추가
similarities = [util.cos_sim(p, d).item() for p, d in zip(purpose_embeddings, description_embeddings)]
df['의미론적유사도'] = similarities

# ===============================================
# 3. 전처리
# ===============================================
vectorizer = TfidfVectorizer()
product_descriptions = df["상품설명"].fillna("").astype(str)
_ = vectorizer.fit_transform(product_descriptions)  # 나중에 feature 확장 가능

bonus_cols = [
    "주거래우대","첫거래우대","나이우대","군필우대",
    "자동이체우대","이벤트우대","개인/법인사업자우대"
]
df["우대금리합"] = df[bonus_cols].fillna(0).sum(axis=1)
df["전체금리"]   = df["기본금리"].fillna(0) + df["우대금리합"]
max_total_rate   = df["전체금리"].max()


# ===============================================
# 4. 점수 계산 함수들
# ===============================================
def filtering(row):
    limit_str = str(row.get("가입제한_조건", "")).lower()
    if "개인사업자" in limit_str and row["직업"] == 0:
        return False
    if "만 65세 이상인 실명의 개인" in limit_str and row["나이"] < 65:
        return False

    target = str(row.get("가입대상고객_조건", "")).lower()
    job = row["직업"]; age = row["나이"]; 군필 = row["군필"]

    if not any([
        "제한없음" in target,
        "실명의 개인" in target,
        ("군인" in target and 군필 == 1),
        ("개인사업자" in target and job == 0),
        ("법인사업자" in target and job == 1),
        ("개인사업자 및 법인사업자" in target and job in {1, 2}),
        ("법인사업자" in target and job == 1)
    ]):
        return False

    if "실명의 개인 및 개인사업자" in target and job == 2:
        return False
    if "만 50세 이상인 실명의 개인" in target and age < 50:
        return False
    if "만 65세 이상인 실명의 개" in target and age < 65:
        return False
    if "미성년자" in target and age > 18:
        return False
    if "청년" in target and not (19 <= age <= 34):
        return False

    period = row["목표기간(개월)"]
    if not (row["계약최소개월"] <= period <= row["계약최대개월"]):
        return False
    
    return True


def profitability(row):
    base_rate = row["기본금리"] or 0.0
    total_bonus = 0.0
    cats = [c.strip() for c in str(row["카테고리"]).split(",")]

    for cat in cats:
        if cat == "주거래" and row["주거래은행"] == row["은행명"]:
            total_bonus += row["주거래우대"]
        elif cat == "첫거래":
            used = str(row["사용해본은행"]).split(",")
            if row["은행명"] not in used:
                total_bonus += row["첫거래우대"]
        elif cat == "군필여부" and row["군필"] == 1:
            total_bonus += row["군필우대"]
        elif cat == "자동이체":
            total_bonus += row["자동이체우대"]
        elif cat == "이벤트":
            total_bonus += row["이벤트우대"]
        elif cat == "개인/법인" and row["직업"] in (0, 1):
            total_bonus += row["개인/법인사업자우대"]
        elif cat == "법인" and row["직업"] == 1:
            total_bonus += row["개인/법인사업자우대"]
        elif cat == "나이":
            age = row["나이"]
            cond = str(row["가입대상고객_조건"])
            if "미성년자" in cond and age <= 19:
                total_bonus += row["나이우대"]
            elif "청년" in cond and 20 <= age <= 35:
                total_bonus += row["나이우대"]
            elif "만 50세 이상인 실명의 개인" in cond and 50 <= age < 65:
                total_bonus += row["나이우대"]
            elif "만 65세 이상인 실명의 개인" in cond and age >= 65:
                total_bonus += row["나이우대"]

    best_rate = base_rate + total_bonus
    return (best_rate * 40 / max_total_rate) if max_total_rate > 0 else 0


def decision_making(row):
    decision_score = 0.0
    try:
        방식 = row["예금입출금방식"]
        rate = float(row.get("최고우대금리", 0))
        itype = int(row.get("이자계산방법", 1))
        months = row["목표기간(개월)"]
        goal = row["목표금액(만원)"] * 10000

        def compute_future_value(principal, rate, months, itype):
            r = rate / 100
            if itype == 1:
                return principal * (1 + r * months / 12)
            elif itype in (2, 3):
                return principal * ((1 + r / 12) ** months)
            return 0

        def compute_required_principal(goal, rate, months, itype):
            r = rate / 100
            if itype == 1:
                return goal / (1 + r * months / 12)
            elif itype in (2, 3):
                return goal / ((1 + r / 12) ** months)
            return goal

        if 방식 == 1:  # 예금
            required = compute_required_principal(goal, rate, months, itype)
            future = compute_future_value(required, rate, months, itype)

            if future >= goal:
                decision_score += 4
            if required <= 1_000_000:
                decision_score += 6
            elif required <= 3_000_000:
                decision_score += 4
            elif required <= 5_000_000:
                decision_score += 2
        elif 방식 == 2:  # 적금
            monthly = goal / months
            total = sum(
                compute_future_value(monthly, rate, months - i + 1, itype)
                for i in range(1, months + 1)
            )
            if total >= goal:
                decision_score += 4
            if monthly <= 400_000:
                decision_score += 6
            elif monthly <= 600_000:
                decision_score += 4
            elif monthly <= 800_000:
                decision_score += 2
    except:
        pass
    return decision_score


def target_period(row):
    try:
        contract_min = int(row["계약최소개월"])
        contract_max = int(row["계약최대개월"])
        target_period = int(row["목표기간(개월)"])
        if contract_min <= target_period <= contract_max:
            half_range = (contract_max - contract_min) / 2
            if half_range == 0:
                return 10.0 if target_period == contract_min else 0.0
            center = contract_min + half_range
            dist = abs(target_period - center)
            normalized = dist / half_range
            return 10 * math.exp(-2.0 * (normalized ** 2))
        return 0.0
    except:
        return 0.0


def target_amount(row):
    try:
        target_amount = row["목표금액(만원)"]
        min_val = row["가입최소금액"]
        max_val = row["가입최대금액"]

        product_min = 0.0 if "제한" in str(min_val) else float(min_val) / 10000
        product_max = float("inf") if "제한" in str(max_val) else float(max_val) / 10000

        if product_min <= target_amount <= product_max:
            if product_max == float("inf"):
                normalized = product_min / max(target_amount, 1e-6)
                return 10 * math.exp(-2.0 * (normalized ** 2))
            half_range = (product_max - product_min) / 2
            if half_range == 0:
                return 10.0 if target_amount == product_min else 0.0
            center = product_min + half_range
            dist = abs(target_amount - center)
            normalized = dist / half_range
            return 10 * math.exp(-2.0 * (normalized ** 2))
        return 0.0
    except:
        return 0.0


def calculate_score(row):
    if not filtering(row):
        return 0.0
    rate_score = profitability(row)
    history_score = 10 if row.get("예적금만기경험", False) else 0
    nlp_score = row['의미론적유사도'] * 20
    decision_score = decision_making(row)
    period_score = target_period(row)
    amount_score = target_amount(row)
    total = rate_score + history_score + nlp_score + decision_score + period_score + amount_score
    return round(min(total, 100), 2)


# ===============================================
# 5. 학습 & 저장
# ===============================================
df["적합도점수"] = df.apply(calculate_score, axis=1)

X = df.drop(columns=["적합도점수"])
Y = df["적합도점수"]
X = pd.get_dummies(X).fillna(0)

X_train, X_test, Y_train, Y_test = train_test_split(X, Y, test_size=0.2, random_state=42)
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, Y_train)

joblib.dump(model, os.path.join(MODEL_DIR, "예적금추천모델.pkl"))
print(f"✅ 모델 저장 완료")
