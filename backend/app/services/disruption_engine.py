"""Disruption Engine — Background service that checks weather/AQI every 15 minutes."""

import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.worker import Worker
from app.models.policy import Policy
from app.models.claim import Claim
from app.models.payout import Payout
from app.models.disruption_log import DisruptionLog
from app.services.weather_service import get_current_weather, get_air_pollution
from app.services.payment_service import process_payout
from app.schemas.policy import PLAN_CONFIG

logger = logging.getLogger("gigshield.disruption_engine")


async def check_disruptions_for_pincode(pincode: str, db: Session) -> dict:
    """Check all disruption types for a given pincode.
    
    Returns summary of checks performed and claims created.
    """
    results = {
        "pincode": pincode,
        "checks_performed": [],
        "thresholds_breached": [],
        "claims_created": 0,
    }

    
    weather = await get_current_weather(pincode)
    rain_1h = weather.get("rain", {}).get("1h", 0)
    temp = weather.get("main", {}).get("temp", 30)

    
    rain_log = DisruptionLog(
        pincode=pincode,
        disruption_type="RAIN",
        api_data={"rain_1h": rain_1h, "source": "OpenWeatherMap"},
        threshold_breached=False,
        checked_at=datetime.now(timezone.utc),
    )

    
    temp_log = DisruptionLog(
        pincode=pincode,
        disruption_type="HEAT",
        api_data={"temp": temp, "source": "OpenWeatherMap"},
        threshold_breached=False,
        checked_at=datetime.now(timezone.utc),
    )

    results["checks_performed"].append({"type": "RAIN", "value": rain_1h, "unit": "mm/hr"})
    results["checks_performed"].append({"type": "HEAT", "value": temp, "unit": "°C"})

    
    aqi_data = await get_air_pollution(pincode)
    aqi_value = aqi_data.get("aqi", 0)

    aqi_log = DisruptionLog(
        pincode=pincode,
        disruption_type="AQI",
        api_data={"aqi": aqi_value, "source": "OpenWeatherMap/IQAir"},
        threshold_breached=False,
        checked_at=datetime.now(timezone.utc),
    )

    results["checks_performed"].append({"type": "AQI", "value": aqi_value, "unit": "index"})

    
    active_workers = (
        db.query(Worker)
        .join(Policy, Worker.id == Policy.worker_id)
        .filter(Worker.pincode == pincode)
        .filter(Policy.status == "ACTIVE")
        .all()
    )

    for worker in active_workers:
        policy = (
            db.query(Policy)
            .filter(Policy.worker_id == worker.id, Policy.status == "ACTIVE")
            .first()
        )
        if not policy:
            continue

        plan = PLAN_CONFIG.get(policy.plan_type, {})
        hourly_rate = worker.avg_earnings / worker.avg_hours if worker.avg_hours > 0 else 50

        
        rain_threshold = plan.get("rain_threshold")
        if rain_threshold and rain_1h > rain_threshold:
            rain_log.threshold_breached = True
            disruption_hours = 2.0  
            payout = min(disruption_hours * hourly_rate, policy.max_payout)
            claim = _create_claim(
                db, worker, policy, "RAIN",
                {"rain_1h": rain_1h, "threshold": rain_threshold, "timestamp": datetime.now(timezone.utc).isoformat()},
                disruption_hours, payout
            )
            if claim:
                results["claims_created"] += 1
                results["thresholds_breached"].append({
                    "type": "RAIN", "value": rain_1h, "threshold": rain_threshold, "worker_id": worker.id
                })

        
        temp_threshold = plan.get("temp_threshold")
        if temp_threshold and temp > temp_threshold:
            temp_log.threshold_breached = True
            disruption_hours = 3.0  
            payout = min(disruption_hours * hourly_rate, policy.max_payout)
            claim = _create_claim(
                db, worker, policy, "HEAT",
                {"temp": temp, "threshold": temp_threshold, "timestamp": datetime.now(timezone.utc).isoformat()},
                disruption_hours, payout
            )
            if claim:
                results["claims_created"] += 1
                results["thresholds_breached"].append({
                    "type": "HEAT", "value": temp, "threshold": temp_threshold, "worker_id": worker.id
                })

        
        aqi_threshold = plan.get("aqi_threshold")
        if aqi_threshold and aqi_value > aqi_threshold:
            aqi_log.threshold_breached = True
            disruption_hours = 4.0  
            payout = min(disruption_hours * hourly_rate, policy.max_payout)
            claim = _create_claim(
                db, worker, policy, "AQI",
                {"aqi": aqi_value, "threshold": aqi_threshold, "timestamp": datetime.now(timezone.utc).isoformat()},
                disruption_hours, payout
            )
            if claim:
                results["claims_created"] += 1
                results["thresholds_breached"].append({
                    "type": "AQI", "value": aqi_value, "threshold": aqi_threshold, "worker_id": worker.id
                })

    
    db.add_all([rain_log, temp_log, aqi_log])
    db.commit()

    return results


def _create_claim(db: Session, worker: Worker, policy: Policy,
                  disruption_type: str, trigger_data: dict,
                  disruption_hours: float, payout_amount: float) -> Claim | None:
    """Create a claim and auto-initiate payout."""
    
    from datetime import date
    existing = (
        db.query(Claim)
        .filter(
            Claim.worker_id == worker.id,
            Claim.disruption_type == disruption_type,
            Claim.created_at >= datetime.combine(date.today(), datetime.min.time()),
        )
        .first()
    )
    if existing:
        logger.info(f"Claim already exists today for worker {worker.id}, type {disruption_type}")
        return None

    claim = Claim(
        worker_id=worker.id,
        policy_id=policy.id,
        disruption_type=disruption_type,
        trigger_data=trigger_data,
        disruption_hours=disruption_hours,
        payout_amount=round(payout_amount, 2),
        status="APPROVED",
    )
    db.add(claim)
    db.flush()

    
    payout_result = process_payout(
        amount_inr=claim.payout_amount,
        upi_id=worker.upi_id or "default@upi",
        worker_id=worker.id,
        claim_id=claim.id,
    )

    payout = Payout(
        claim_id=claim.id,
        worker_id=worker.id,
        amount=claim.payout_amount,
        upi_id=worker.upi_id or "default@upi",
        razorpay_payout_id=payout_result.get("payout_id"),
        status="COMPLETED",
        processed_at=datetime.now(timezone.utc),
    )
    db.add(payout)

    claim.status = "PAID"
    db.commit()

    logger.info(f"Claim #{claim.id} created and paid for worker {worker.id}: {disruption_type} → ₹{claim.payout_amount}")
    return claim


async def run_scheduled_check():
    """Run disruption checks for all active zones. Called by APScheduler every 15 min."""
    db = SessionLocal()
    try:
        
        pincodes = (
            db.query(Worker.pincode)
            .join(Policy, Worker.id == Policy.worker_id)
            .filter(Policy.status == "ACTIVE")
            .distinct()
            .all()
        )

        for (pincode,) in pincodes:
            try:
                await check_disruptions_for_pincode(pincode, db)
            except Exception as e:
                logger.error(f"Error checking disruptions for pincode {pincode}: {e}")
    finally:
        db.close()
