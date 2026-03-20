"""Mock endpoints — Curfew alerts, platform status (admin-toggleable)."""

from fastapi import APIRouter
from datetime import datetime, timezone, timedelta
from app.schemas.disruption import CurfewAlertResponse, PlatformStatusResponse

router = APIRouter(prefix="/api/mock", tags=["Mock"])


_curfew_state: dict[str, dict] = {}
_platform_state: dict[str, dict] = {
    "Zomato": {"status": "OPERATIONAL", "downtime_hours": 0},
    "Swiggy": {"status": "OPERATIONAL", "downtime_hours": 0},
}


@router.get("/curfew-alerts/{pincode}", response_model=CurfewAlertResponse)
async def get_curfew_alert(pincode: str):
    """Get mock curfew/bandh alert for a pincode."""
    state = _curfew_state.get(pincode)
    if state and state.get("is_active"):
        return CurfewAlertResponse(
            pincode=pincode,
            is_active=True,
            reason=state.get("reason", "Local bandh declared"),
            start_time=state.get("start_time"),
            end_time=state.get("end_time"),
        )
    return CurfewAlertResponse(pincode=pincode, is_active=False)


@router.post("/curfew-alerts/{pincode}/activate")
async def activate_curfew(pincode: str, reason: str = "Local bandh declared"):
    """Admin: activate a mock curfew for a pincode."""
    now = datetime.now(timezone.utc)
    _curfew_state[pincode] = {
        "is_active": True,
        "reason": reason,
        "start_time": now,
        "end_time": now + timedelta(hours=12),
    }
    return {"message": f"Curfew activated for {pincode}", "state": _curfew_state[pincode]}


@router.post("/curfew-alerts/{pincode}/deactivate")
async def deactivate_curfew(pincode: str):
    """Admin: deactivate a mock curfew for a pincode."""
    _curfew_state[pincode] = {"is_active": False}
    return {"message": f"Curfew deactivated for {pincode}"}


@router.get("/platform-status/{platform}", response_model=PlatformStatusResponse)
async def get_platform_status(platform: str):
    """Get mock platform status (Zomato/Swiggy)."""
    state = _platform_state.get(platform, {"status": "OPERATIONAL", "downtime_hours": 0})
    return PlatformStatusResponse(
        platform=platform,
        status=state["status"],
        downtime_hours=state["downtime_hours"],
        last_checked=datetime.now(timezone.utc),
    )


@router.post("/platform-status/{platform}/set")
async def set_platform_status(platform: str, status: str = "OPERATIONAL", downtime_hours: float = 0):
    """Admin: set mock platform status."""
    if status not in ("OPERATIONAL", "DEGRADED", "DOWN"):
        return {"error": "Status must be OPERATIONAL, DEGRADED, or DOWN"}
    _platform_state[platform] = {"status": status, "downtime_hours": downtime_hours}
    return {"message": f"{platform} set to {status}", "state": _platform_state[platform]}
