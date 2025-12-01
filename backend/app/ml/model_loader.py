import joblib
import os
import pandas as pd
from backend.app.config import MODEL_DIR  

class ModelService:
    def __init__(self):
        model_path = os.path.join(MODEL_DIR, "예적금추천모델.pkl")
        self.model = joblib.load(model_path)
        self.feature_cols = getattr(self.model, "feature_names_in_", None)

    def predict_scores(self, df: pd.DataFrame):
        X = pd.get_dummies(df)
        if self.feature_cols is not None:
            X = X.reindex(columns=self.feature_cols, fill_value=0)
        return self.model.predict(X)
