"""Payouts router — Process and history."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.database import get_db
from app.models.payout import Payout
from app.models.claim import Claim
from app.models.worker import Worker
from app.schemas.payout import PayoutProcessRequest, PayoutResponse
from app.services.payment_service import process_payout

router = APIRouter(prefix="/api/payouts", tags=["Payouts"])


@router.post("/process", response_model=PayoutResponse)
async def process_payout_endpoint(request: PayoutProcessRequest, db: Session = Depends(get_db)):
    """Initiate a Razorpay payout (test mode)."""
    
    claim = db.query(Claim).filter(Claim.id == request.claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    
    worker = db.query(Worker).filter(Worker.id == request.worker_id).first()
    upi_id = request.upi_id or (worker.upi_id if worker else "default@upi")

    
    result = process_payout(
        amount_inr=request.amount,
        upi_id=upi_id,
        worker_id=request.worker_id,
        claim_id=request.claim_id,
    )

    
    payout = Payout(
        claim_id=request.claim_id,
        worker_id=request.worker_id,
        amount=request.amount,
        upi_id=upi_id,
        razorpay_payout_id=result.get("payout_id"),
        status="COMPLETED",
        processed_at=datetime.now(timezone.utc),
    )
    db.add(payout)

    
    claim.status = "PAID"
    db.commit()
    db.refresh(payout)

    return payout


@router.get("/{worker_id}", response_model=list[PayoutResponse])
async def get_payout_history(worker_id: int, db: Session = Depends(get_db)):
    """Get payout history for a worker."""
    payouts = (
        db.query(Payout)
        .filter(Payout.worker_id == worker_id)
        .order_by(Payout.created_at.desc())
        .all()
    )
    return payouts
