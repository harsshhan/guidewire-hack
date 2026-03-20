"""Worker model."""

from sqlalchemy import Column, Integer, String, Float, DateTime, func
from app.database import Base


class Worker(Base):
    __tablename__ = "workers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    phone = Column(String(15), unique=True, nullable=False, index=True)
    city = Column(String(100), nullable=False)
    pincode = Column(String(10), nullable=False, index=True)
    platform = Column(String(50), nullable=False)  
    avg_hours = Column(Float, nullable=False, default=8.0)
    avg_earnings = Column(Float, nullable=False, default=500.0)
    vehicle_type = Column(String(50), nullable=False, default="2-wheeler")
    zone_risk_score = Column(Float, nullable=True)
    firebase_uid = Column(String(255), nullable=True, unique=True)
    upi_id = Column(String(255), nullable=True)
    language = Column(String(10), default="en")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
