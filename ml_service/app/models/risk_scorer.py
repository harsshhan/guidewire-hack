"""Zone Risk Scorer — XGBoost model for predicting zone risk (0-100)."""

import os
import pickle
import logging
import numpy as np
import pandas as pd
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error

logger = logging.getLogger("gigshield.ml.risk_scorer")

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "risk_model.pkl")
ENCODERS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "encoders.pkl")
DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic_data.csv")


class RiskScorer:
    """XGBoost-based zone risk scorer."""

    def __init__(self):
        self.model = None
        self.encoders = {}
        self._load_or_train()

    def _load_or_train(self):
        """Load existing model or train a new one."""
        if os.path.exists(MODEL_PATH) and os.path.exists(ENCODERS_PATH):
            try:
                with open(MODEL_PATH, "rb") as f:
                    self.model = pickle.load(f)
                with open(ENCODERS_PATH, "rb") as f:
                    self.encoders = pickle.load(f)
                logger.info("Loaded existing risk model")
                return
            except Exception:
                pass

        self._train()

    def _train(self):
        """Train the XGBoost risk scorer on synthetic data."""
        
        if not os.path.exists(DATA_PATH):
            from app.data.generate_synthetic import generate_training_data
            df = generate_training_data()
            os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
            df.to_csv(DATA_PATH, index=False)
        else:
            df = pd.read_csv(DATA_PATH)

        
        cat_columns = ["city", "season", "vehicle_type"]
        for col in cat_columns:
            le = LabelEncoder()
            df[col + "_encoded"] = le.fit_transform(df[col])
            self.encoders[col] = le

        
        feature_cols = [
            "city_encoded", "season_encoded", "vehicle_type_encoded",
            "avg_working_hours", "base_rain", "base_temp", "base_aqi", "lat",
        ]
        X = df[feature_cols]
        y = df["risk_score"]

        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        
        self.model = XGBRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42,
        )
        self.model.fit(X_train, y_train)

        
        y_pred = self.model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        logger.info(f"Risk model trained — MAE: {mae:.2f}")

        
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        with open(MODEL_PATH, "wb") as f:
            pickle.dump(self.model, f)
        with open(ENCODERS_PATH, "wb") as f:
            pickle.dump(self.encoders, f)

    def predict(self, pincode: str, city: str, avg_working_hours: float,
                vehicle_type: str, season: str = "monsoon") -> float:
        """Predict risk score for a zone/worker combination."""
        from app.data.generate_synthetic import PINCODES

        
        info = PINCODES.get(pincode, {"city": city, "base_rain": 12, "base_temp": 33, "base_aqi": 120, "lat": 20.0})

        
        def safe_encode(col, value):
            le = self.encoders.get(col)
            if le and value in le.classes_:
                return le.transform([value])[0]
            return 0

        features = np.array([[
            safe_encode("city", city),
            safe_encode("season", season),
            safe_encode("vehicle_type", vehicle_type),
            avg_working_hours,
            info["base_rain"],
            info["base_temp"],
            info["base_aqi"],
            info["lat"],
        ]])

        score = self.model.predict(features)[0]
        return round(min(100, max(0, float(score))), 1)



_scorer = None


def get_scorer() -> RiskScorer:
    global _scorer
    if _scorer is None:
        _scorer = RiskScorer()
    return _scorer
