"""Disruption schemas."""

from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class DisruptionCheckResponse(BaseModel):
    pincode: str
    checks_performed: list[dict]
    thresholds_breached: list[dict]
    claims_created: int


class DisruptionLogResponse(BaseModel):
    id: int
    pincode: str
    disruption_type: str
    api_data: Optional[Any] = None
    threshold_breached: bool
    checked_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CurfewAlertResponse(BaseModel):
    pincode: str
    is_active: bool
    reason: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None


class PlatformStatusResponse(BaseModel):
    platform: str
    status: str  
    downtime_hours: float = 0
    last_checked: Optional[datetime] = None
