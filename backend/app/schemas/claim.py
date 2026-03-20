"""Claim schemas."""

from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ClaimTriggerRequest(BaseModel):
    worker_id: int
    policy_id: int
    disruption_type: str
    trigger_data: dict
    disruption_hours: float
    payout_amount: float


class ClaimResponse(BaseModel):
    id: int
    worker_id: int
    policy_id: int
    disruption_type: str
    trigger_data: Optional[Any] = None
    disruption_hours: float
    payout_amount: float
    status: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ClaimDetailResponse(ClaimResponse):
    gps_zone_confirmed: bool = True
    payout_timeline: list[dict] = []
