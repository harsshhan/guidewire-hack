"""Disruption log model."""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from app.database import Base


class DisruptionLog(Base):
    __tablename__ = "disruption_logs"

    id = Column(Integer, primary_key=True, index=True)
    pincode = Column(String(10), nullable=False, index=True)
    disruption_type = Column(String(50), nullable=False)  
    api_data = Column(JSONB, nullable=True)
    threshold_breached = Column(Boolean, default=False)
    checked_at = Column(DateTime(timezone=True), server_default=func.now())
