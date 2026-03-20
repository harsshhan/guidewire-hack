"""Claims router — List, detail, trigger."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.database import get_db
from app.models.claim import Claim
from app.models.payout import Payout
from app.schemas.claim import ClaimResponse, ClaimDetailResponse, ClaimTriggerRequest

router = APIRouter(prefix="/api/claims", tags=["Claims"])


@router.get("/{worker_id}", response_model=list[ClaimResponse])
async def get_worker_claims(worker_id: int, db: Session = Depends(get_db)):
    """Get all claims for a worker."""
    claims = (
        db.query(Claim)
        .filter(Claim.worker_id == worker_id)
        .order_by(Claim.created_at.desc())
        .all()
    )
    return claims


@router.get("/detail/{claim_id}", response_model=ClaimDetailResponse)
async def get_claim_detail(claim_id: int, db: Session = Depends(get_db)):
    """Get single claim detail with payout timeline."""
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    
    payout = db.query(Payout).filter(Payout.claim_id == claim_id).first()
    timeline = [
        {"event": "Disruption detected", "time": claim.created_at.isoformat() if claim.created_at else None},
        {"event": "Claim auto-created", "time": claim.created_at.isoformat() if claim.created_at else None},
    ]
    if claim.status in ("APPROVED", "PAID"):
        timeline.append({"event": "Claim approved", "time": claim.created_at.isoformat() if claim.created_at else None})
    if payout:
        timeline.append({
            "event": f"₹{payout.amount} paid to UPI",
            "time": payout.processed_at.isoformat() if payout.processed_at else None,
        })

    return ClaimDetailResponse(
        id=claim.id,
        worker_id=claim.worker_id,
        policy_id=claim.policy_id,
        disruption_type=claim.disruption_type,
        trigger_data=claim.trigger_data,
        disruption_hours=claim.disruption_hours,
        payout_amount=claim.payout_amount,
        status=claim.status,
        created_at=claim.created_at,
        gps_zone_confirmed=True,
        payout_timeline=timeline,
    )


@router.post("/trigger", response_model=ClaimResponse)
async def trigger_claim(request: ClaimTriggerRequest, db: Session = Depends(get_db)):
    """Internal endpoint: manually trigger a claim (used by disruption engine)."""
    claim = Claim(
        worker_id=request.worker_id,
        policy_id=request.policy_id,
        disruption_type=request.disruption_type,
        trigger_data=request.trigger_data,
        disruption_hours=request.disruption_hours,
        payout_amount=request.payout_amount,
        status="PROCESSING",
    )
    db.add(claim)
    db.commit()
    db.refresh(claim)

    return claim
