"""Disruptions router — Manual check endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.disruption import DisruptionCheckResponse
from app.services.disruption_engine import check_disruptions_for_pincode

router = APIRouter(prefix="/api/disruptions", tags=["Disruptions"])


@router.get("/check/{pincode}", response_model=DisruptionCheckResponse)
async def check_disruption(pincode: str, db: Session = Depends(get_db)):
    """Manually trigger disruption check for a pincode zone."""
    result = await check_disruptions_for_pincode(pincode, db)
    return DisruptionCheckResponse(**result)
