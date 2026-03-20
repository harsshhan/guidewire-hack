"""Payout schemas."""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PayoutProcessRequest(BaseModel):
    claim_id: int
    worker_id: int
    amount: float
    upi_id: Optional[str] = None


class PayoutResponse(BaseModel):
    id: int
    claim_id: int
    worker_id: int
    amount: float
    upi_id: Optional[str] = None
    razorpay_payout_id: Optional[str] = None
    status: str
    processed_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
