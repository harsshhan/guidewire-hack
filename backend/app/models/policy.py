"""Policy model."""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, func
from app.database import Base


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id"), nullable=False, index=True)
    plan_type = Column(String(50), nullable=False)  
    weekly_premium = Column(Float, nullable=False)
    adjusted_premium = Column(Float, nullable=False)
    max_payout = Column(Float, nullable=False)
    status = Column(String(20), nullable=False, default="ACTIVE")  
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    auto_renew = Column(Boolean, default=True)
    razorpay_order_id = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
