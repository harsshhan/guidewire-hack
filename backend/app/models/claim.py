"""Claim model."""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import JSONB
from app.database import Base


class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    disruption_type = Column(String(50), nullable=False)  
    trigger_data = Column(JSONB, nullable=True)  
    disruption_hours = Column(Float, nullable=False, default=0)
    payout_amount = Column(Float, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="PROCESSING")  
    created_at = Column(DateTime(timezone=True), server_default=func.now())
