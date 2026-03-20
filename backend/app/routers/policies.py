"""Policies router — Create, get, renew."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta

from app.database import get_db
from app.models.worker import Worker
from app.models.policy import Policy
from app.schemas.policy import PolicyCreateRequest, PolicyResponse, PolicyRenewRequest, PLAN_CONFIG
from app.services import ml_client, payment_service

router = APIRouter(prefix="/api/policies", tags=["Policies"])


@router.post("/create", response_model=PolicyResponse)
async def create_policy(request: PolicyCreateRequest, db: Session = Depends(get_db)):
    """Create a new policy for a worker with AI-adjusted premium."""
    
    worker = db.query(Worker).filter(Worker.id == request.worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    
    existing = (
        db.query(Policy)
        .filter(Policy.worker_id == request.worker_id, Policy.status == "ACTIVE")
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Worker already has an active policy. Renew or cancel the existing one first.")

    
    plan = PLAN_CONFIG.get(request.plan_type)
    if not plan:
        raise HTTPException(status_code=400, detail=f"Invalid plan type: {request.plan_type}")

    base_premium = plan["weekly_premium"]
    max_payout = plan["max_payout"]

    
    risk_score = worker.zone_risk_score or 50.0
    premium_data = await ml_client.get_adjusted_premium(base_premium, risk_score)
    adjusted_premium = premium_data.get("adjusted_premium", base_premium)

    
    order = payment_service.create_razorpay_order(adjusted_premium, worker.id, request.plan_type)

    
    now = datetime.now(timezone.utc)
    policy = Policy(
        worker_id=worker.id,
        plan_type=request.plan_type,
        weekly_premium=base_premium,
        adjusted_premium=adjusted_premium,
        max_payout=max_payout,
        status="ACTIVE",
        start_date=now,
        end_date=now + timedelta(days=7),
        auto_renew=request.auto_renew,
        razorpay_order_id=order.get("order_id"),
    )
    db.add(policy)
    db.commit()
    db.refresh(policy)

    return policy


@router.get("/{worker_id}", response_model=PolicyResponse | None)
async def get_active_policy(worker_id: int, db: Session = Depends(get_db)):
    """Get the active policy for a worker."""
    policy = (
        db.query(Policy)
        .filter(Policy.worker_id == worker_id, Policy.status == "ACTIVE")
        .first()
    )
    if not policy:
        raise HTTPException(status_code=404, detail="No active policy found")
    return policy


@router.get("/{worker_id}/all", response_model=list[PolicyResponse])
async def get_all_policies(worker_id: int, db: Session = Depends(get_db)):
    """Get all policies (history) for a worker."""
    policies = db.query(Policy).filter(Policy.worker_id == worker_id).order_by(Policy.created_at.desc()).all()
    return policies


@router.put("/{policy_id}/renew", response_model=PolicyResponse)
async def renew_policy(policy_id: int, request: PolicyRenewRequest, db: Session = Depends(get_db)):
    """Renew a policy for another week."""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")

    worker = db.query(Worker).filter(Worker.id == policy.worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    
    risk_score = worker.zone_risk_score or 50.0
    premium_data = await ml_client.get_adjusted_premium(policy.weekly_premium, risk_score)
    adjusted_premium = premium_data.get("adjusted_premium", policy.weekly_premium)

    
    order = payment_service.create_razorpay_order(adjusted_premium, worker.id, policy.plan_type)

    
    now = datetime.now(timezone.utc)
    policy.adjusted_premium = adjusted_premium
    policy.start_date = now
    policy.end_date = now + timedelta(days=7)
    policy.status = "ACTIVE"
    policy.razorpay_order_id = order.get("order_id")

    db.commit()
    db.refresh(policy)

    return policy
