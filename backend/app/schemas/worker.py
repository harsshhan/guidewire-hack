"""Worker schemas."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class WorkerProfileCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    phone: str = Field(..., min_length=10, max_length=15)
    city: str = Field(..., min_length=2, max_length=100)
    pincode: str = Field(..., min_length=6, max_length=10)
    platform: str = Field(..., pattern="^(Zomato|Swiggy|Both)$")
    avg_hours: float = Field(..., ge=4, le=14)
    avg_earnings: float = Field(..., ge=0)
    vehicle_type: str = Field(..., pattern="^(bicycle|2-wheeler)$")
    upi_id: Optional[str] = None
    language: Optional[str] = "en"
    firebase_uid: Optional[str] = None


class WorkerProfileUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None
    platform: Optional[str] = None
    avg_hours: Optional[float] = None
    avg_earnings: Optional[float] = None
    vehicle_type: Optional[str] = None
    upi_id: Optional[str] = None
    language: Optional[str] = None


class WorkerProfileResponse(BaseModel):
    id: int
    name: str
    phone: str
    city: str
    pincode: str
    platform: str
    avg_hours: float
    avg_earnings: float
    vehicle_type: str
    zone_risk_score: Optional[float] = None
    upi_id: Optional[str] = None
    language: str = "en"
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ZoneStats(BaseModel):
    avg_rain_disruption_days: float
    avg_aqi_breach_days: float
    estimated_monthly_income_at_risk: float


class RiskProfileResponse(BaseModel):
    worker_id: int
    zone_risk_score: float
    risk_level: str  
    zone_stats: ZoneStats


class ActivePolicyCard(BaseModel):
    plan_name: str
    weekly_premium: float
    coverage_amount: float
    days_remaining: int
    status: str


class DisruptionMonitor(BaseModel):
    rain_mm_hr: float
    aqi: int
    temperature: float
    rain_breached: bool = False
    aqi_breached: bool = False
    temp_breached: bool = False


class RecentPayout(BaseModel):
    disruption_type: str
    amount: float
    date: datetime
    status: str


class DashboardResponse(BaseModel):
    worker_name: str
    is_protected: bool
    active_policy: Optional[ActivePolicyCard] = None
    disruption_monitor: DisruptionMonitor
    earnings_protected: float
    recent_payouts: list[RecentPayout]
