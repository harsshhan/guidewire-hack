"""Workers router — Profile CRUD, risk profile, dashboard."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta

from app.database import get_db
from app.models.worker import Worker
from app.models.policy import Policy
from app.models.claim import Claim
from app.models.payout import Payout
from app.schemas.worker import (
    WorkerProfileCreate, WorkerProfileUpdate, WorkerProfileResponse,
    RiskProfileResponse, ZoneStats, DashboardResponse,
    ActivePolicyCard, DisruptionMonitor, RecentPayout,
)
from app.services import ml_client
from app.services.weather_service import get_current_weather, get_air_pollution
from app.schemas.policy import PLAN_CONFIG

router = APIRouter(prefix="/api/workers", tags=["Workers"])


@router.post("/profile", response_model=WorkerProfileResponse)
async def create_worker_profile(profile: WorkerProfileCreate, db: Session = Depends(get_db)):
    """Create a new worker profile and calculate zone risk score."""
    
    existing = db.query(Worker).filter(Worker.phone == profile.phone).first()
    if existing:
        raise HTTPException(status_code=400, detail="Phone number already registered")

    
    risk_data = await ml_client.get_risk_score(
        pincode=profile.pincode,
        city=profile.city,
        avg_hours=profile.avg_hours,
        vehicle_type=profile.vehicle_type,
        platform=profile.platform,
    )
    risk_score = risk_data.get("risk_score", 50.0)

    worker = Worker(
        name=profile.name,
        phone=profile.phone,
        city=profile.city,
        pincode=profile.pincode,
        platform=profile.platform,
        avg_hours=profile.avg_hours,
        avg_earnings=profile.avg_earnings,
        vehicle_type=profile.vehicle_type,
        zone_risk_score=risk_score,
        upi_id=profile.upi_id,
        language=profile.language or "en",
        firebase_uid=profile.firebase_uid,
    )
    db.add(worker)
    db.commit()
    db.refresh(worker)

    return worker


@router.get("/{worker_id}/profile", response_model=WorkerProfileResponse)
async def get_worker_profile(worker_id: int, db: Session = Depends(get_db)):
    """Get worker profile by ID."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    return worker


@router.put("/{worker_id}/profile", response_model=WorkerProfileResponse)
async def update_worker_profile(worker_id: int, update: WorkerProfileUpdate, db: Session = Depends(get_db)):
    """Update worker profile."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(worker, field, value)

    
    if any(f in update_data for f in ["pincode", "city", "avg_hours", "vehicle_type"]):
        risk_data = await ml_client.get_risk_score(
            pincode=worker.pincode,
            city=worker.city,
            avg_hours=worker.avg_hours,
            vehicle_type=worker.vehicle_type,
            platform=worker.platform,
        )
        worker.zone_risk_score = risk_data.get("risk_score", worker.zone_risk_score)

    db.commit()
    db.refresh(worker)
    return worker


@router.get("/{worker_id}/risk-profile", response_model=RiskProfileResponse)
async def get_risk_profile(worker_id: int, db: Session = Depends(get_db)):
    """Get worker's zone risk score and zone-level stats."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    risk_score = worker.zone_risk_score or 50.0

    
    if risk_score < 35:
        risk_level = "green"
    elif risk_score < 65:
        risk_level = "amber"
    else:
        risk_level = "red"

    
    rain_days = round(risk_score * 0.12, 1)  
    aqi_days = round(risk_score * 0.08, 1)   
    monthly_income = worker.avg_earnings * 26  
    income_at_risk = round(monthly_income * (risk_score / 100) * 0.3, 0)

    return RiskProfileResponse(
        worker_id=worker.id,
        zone_risk_score=risk_score,
        risk_level=risk_level,
        zone_stats=ZoneStats(
            avg_rain_disruption_days=rain_days,
            avg_aqi_breach_days=aqi_days,
            estimated_monthly_income_at_risk=income_at_risk,
        ),
    )


@router.get("/{worker_id}/dashboard", response_model=DashboardResponse)
async def get_dashboard(worker_id: int, db: Session = Depends(get_db)):
    """Get aggregated dashboard data for a worker."""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    
    active_policy = (
        db.query(Policy)
        .filter(Policy.worker_id == worker_id, Policy.status == "ACTIVE")
        .first()
    )

    policy_card = None
    if active_policy:
        days_remaining = max(0, (active_policy.end_date - datetime.now(timezone.utc)).days)
        policy_card = ActivePolicyCard(
            plan_name=active_policy.plan_type.capitalize(),
            weekly_premium=active_policy.adjusted_premium,
            coverage_amount=active_policy.max_payout,
            days_remaining=days_remaining,
            status=active_policy.status,
        )

    
    weather = await get_current_weather(worker.pincode)
    aqi_data = await get_air_pollution(worker.pincode)

    rain_mm = weather.get("rain", {}).get("1h", 0)
    temp = weather.get("main", {}).get("temp", 30)
    aqi = aqi_data.get("aqi", 50)

    
    plan_config = PLAN_CONFIG.get(active_policy.plan_type, {}) if active_policy else {}
    rain_threshold = plan_config.get("rain_threshold", 20)
    aqi_threshold = plan_config.get("aqi_threshold", 300)
    temp_threshold = plan_config.get("temp_threshold", 45)

    monitor = DisruptionMonitor(
        rain_mm_hr=rain_mm,
        aqi=aqi,
        temperature=temp,
        rain_breached=rain_mm > rain_threshold if rain_threshold else False,
        aqi_breached=aqi > aqi_threshold if aqi_threshold else False,
        temp_breached=temp > temp_threshold if temp_threshold else False,
    )

    
    total_payouts = (
        db.query(Payout)
        .filter(Payout.worker_id == worker_id, Payout.status == "COMPLETED")
        .all()
    )
    earnings_protected = sum(p.amount for p in total_payouts)

    
    recent = (
        db.query(Payout)
        .join(Claim, Payout.claim_id == Claim.id)
        .filter(Payout.worker_id == worker_id)
        .order_by(Payout.created_at.desc())
        .limit(3)
        .all()
    )

    recent_payouts = []
    for p in recent:
        claim = db.query(Claim).filter(Claim.id == p.claim_id).first()
        recent_payouts.append(RecentPayout(
            disruption_type=claim.disruption_type if claim else "UNKNOWN",
            amount=p.amount,
            date=p.created_at or datetime.now(timezone.utc),
            status=p.status,
        ))

    return DashboardResponse(
        worker_name=worker.name,
        is_protected=active_policy is not None and active_policy.status == "ACTIVE",
        active_policy=policy_card,
        disruption_monitor=monitor,
        earnings_protected=round(earnings_protected, 2),
        recent_payouts=recent_payouts,
    )
