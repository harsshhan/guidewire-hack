"""ML Service HTTP client."""

import httpx
from app.config import get_settings

settings = get_settings()


async def get_risk_score(pincode: str, city: str, avg_hours: float,
                         vehicle_type: str, platform: str) -> dict:
    """Call ML service to get zone risk score."""
    url = f"{settings.ML_SERVICE_URL}/api/ml/risk-score"
    payload = {
        "pincode": pincode,
        "city": city,
        "avg_working_hours": avg_hours,
        "vehicle_type": vehicle_type,
        "platform": platform,
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, timeout=10.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            
            return _fallback_risk_score(pincode, avg_hours)


async def get_adjusted_premium(base_premium: float, risk_score: float) -> dict:
    """Call ML service to get adjusted premium."""
    url = f"{settings.ML_SERVICE_URL}/api/ml/premium-adjust"
    payload = {
        "base_premium": base_premium,
        "zone_risk_score": risk_score,
        "historical_claim_rate": 0.15,  
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, timeout=10.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            
            return _fallback_premium_adjust(base_premium, risk_score)


async def check_fraud(worker_id: int, lat: float, lon: float,
                      zone_pincode: str, hours_logged: float) -> dict:
    """Call ML service fraud detector."""
    url = f"{settings.ML_SERVICE_URL}/api/ml/fraud-check"
    payload = {
        "worker_id": worker_id,
        "worker_lat": lat,
        "worker_lon": lon,
        "zone_pincode": zone_pincode,
        "working_hours_logged": hours_logged,
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, timeout=10.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return {"is_fraud": False, "reason": "ML service unavailable, defaulting to pass"}


def _fallback_risk_score(pincode: str, avg_hours: float) -> dict:
    """Simple rule-based risk score fallback."""
    
    city_risk = {
        "110001": 75, "110020": 72,
        "400001": 65, "400050": 63,
        "600001": 60, "600028": 58,
        "560001": 40, "560034": 38,
        "500001": 50, "500032": 48,
    }
    base = city_risk.get(pincode, 50)
    
    hour_factor = min(avg_hours / 14.0 * 15, 15)
    score = min(100, base + hour_factor)
    return {"risk_score": round(score, 1), "fallback": True}


def _fallback_premium_adjust(base_premium: float, risk_score: float) -> dict:
    """Simple rule-based premium adjustment fallback."""
    if risk_score < 30:
        discount = 0.20
    elif risk_score < 50:
        discount = 0.12
    elif risk_score < 70:
        discount = 0.05
    else:
        discount = 0.0

    discount_amount = round(base_premium * discount, 2)
    adjusted = round(base_premium - discount_amount, 2)
    return {
        "adjusted_premium": adjusted,
        "discount_applied": discount_amount,
        "justification": f"Zone risk score {risk_score}: {int(discount*100)}% discount applied",
        "fallback": True,
    }
