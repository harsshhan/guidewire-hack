"""GigShield ML Microservice — FastAPI Application."""

import logging
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("gigshield.ml")

app = FastAPI(
    title="GigShield ML Service",
    description="AI/ML microservice for risk scoring, premium adjustment, and fraud detection",
    version="1.0.0",
)




class RiskScoreRequest(BaseModel):
    pincode: str
    city: str
    avg_working_hours: float = 8.0
    vehicle_type: str = "2-wheeler"
    platform: str = "Zomato"
    season: Optional[str] = "monsoon"


class RiskScoreResponse(BaseModel):
    risk_score: float
    risk_level: str
    pincode: str
    city: str


class PremiumAdjustRequest(BaseModel):
    base_premium: float
    zone_risk_score: float
    historical_claim_rate: float = 0.15


class PremiumAdjustResponse(BaseModel):
    base_premium: float
    adjusted_premium: float
    discount_applied: float
    discount_rate: float
    justification: str


class FraudCheckRequest(BaseModel):
    worker_id: int
    worker_lat: float
    worker_lon: float
    zone_pincode: str
    working_hours_logged: float


class FraudCheckResponse(BaseModel):
    worker_id: int
    is_fraud: bool
    flags: list[str]
    distance_from_zone_km: Optional[float] = None
    working_hours_logged: float
    reason: str




@app.get("/")
async def root():
    return {"service": "GigShield ML", "version": "1.0.0", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "ml_service"}


@app.post("/api/ml/risk-score", response_model=RiskScoreResponse)
async def predict_risk_score(request: RiskScoreRequest):
    """Predict zone risk score using XGBoost model."""
    from app.models.risk_scorer import get_scorer

    scorer = get_scorer()
    score = scorer.predict(
        pincode=request.pincode,
        city=request.city,
        avg_working_hours=request.avg_working_hours,
        vehicle_type=request.vehicle_type,
        season=request.season or "monsoon",
    )

    
    if score < 35:
        risk_level = "green"
    elif score < 65:
        risk_level = "amber"
    else:
        risk_level = "red"

    return RiskScoreResponse(
        risk_score=score,
        risk_level=risk_level,
        pincode=request.pincode,
        city=request.city,
    )


@app.post("/api/ml/premium-adjust", response_model=PremiumAdjustResponse)
async def adjust_premium(request: PremiumAdjustRequest):
    """Adjust premium using risk score and claim history."""
    from app.models.premium_adjuster import get_adjuster

    adjuster = get_adjuster()
    result = adjuster.adjust(
        base_premium=request.base_premium,
        zone_risk_score=request.zone_risk_score,
        historical_claim_rate=request.historical_claim_rate,
    )

    return PremiumAdjustResponse(**result)


@app.post("/api/ml/fraud-check", response_model=FraudCheckResponse)
async def check_fraud(request: FraudCheckRequest):
    """Check for potential fraud using GPS and hours validation."""
    from app.models.fraud_detector import get_detector

    detector = get_detector()
    result = detector.check(
        worker_id=request.worker_id,
        worker_lat=request.worker_lat,
        worker_lon=request.worker_lon,
        zone_pincode=request.zone_pincode,
        working_hours_logged=request.working_hours_logged,
    )

    return FraudCheckResponse(**result)
