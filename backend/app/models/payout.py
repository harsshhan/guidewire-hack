"""Payout model."""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, func
from app.database import Base


class Payout(Base):
    __tablename__ = "payouts"

    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(Integer, ForeignKey("claims.id"), nullable=False, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    upi_id = Column(String(255), nullable=True)
    razorpay_payout_id = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, default="PENDING")  
    processed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
