"""Policy schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PolicyCreateRequest(BaseModel):
    worker_id: int
    plan_type: str = Field(..., pattern="^(basic|standard|pro)$")
    auto_renew: bool = True
    razorpay_payment_id: Optional[str] = None


class PolicyResponse(BaseModel):
    id: int
    worker_id: int
    plan_type: str
    weekly_premium: float
    adjusted_premium: float
    max_payout: float
    status: str
    start_date: datetime
    end_date: datetime
    auto_renew: bool
    razorpay_order_id: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PolicyRenewRequest(BaseModel):
    razorpay_payment_id: Optional[str] = None



PLAN_CONFIG = {
    "basic": {
        "weekly_premium": 29.0,
        "max_payout": 500.0,
        "rain_threshold": 20.0,  
        "aqi_threshold": 300,
        "temp_threshold": None,  
    },
    "standard": {
        "weekly_premium": 49.0,
        "max_payout": 900.0,
        "rain_threshold": 15.0,
        "aqi_threshold": None,  
        "temp_threshold": 42.0,  
    },
    "pro": {
        "weekly_premium": 79.0,
        "max_payout": 1500.0,
        "rain_threshold": 10.0,
        "aqi_threshold": 250,
        "temp_threshold": 42.0,
    },
}
