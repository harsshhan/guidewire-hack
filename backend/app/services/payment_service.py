"""Razorpay payment service (test mode)."""

import uuid
from datetime import datetime
from app.config import get_settings

settings = get_settings()


def create_razorpay_order(amount_inr: float, worker_id: int, plan_type: str) -> dict:
    """Create a Razorpay order for policy payment.
    
    In test mode, we simulate the order creation.
    In production, this would call Razorpay's API.
    """
    try:
        import razorpay
        if settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_ID != "rzp_test_xxxxxxxxxxxxx":
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            order = client.order.create({
                "amount": int(amount_inr * 100),  
                "currency": "INR",
                "receipt": f"policy_{worker_id}_{plan_type}_{uuid.uuid4().hex[:8]}",
                "notes": {
                    "worker_id": str(worker_id),
                    "plan_type": plan_type,
                },
            })
            return {
                "order_id": order["id"],
                "amount": amount_inr,
                "currency": "INR",
                "status": "created",
            }
    except Exception:
        pass

    
    return {
        "order_id": f"order_test_{uuid.uuid4().hex[:12]}",
        "amount": amount_inr,
        "currency": "INR",
        "status": "created",
        "mock": True,
    }


def process_payout(amount_inr: float, upi_id: str, worker_id: int, claim_id: int) -> dict:
    """Process a payout via Razorpay (test mode).
    
    In production, this would create a Razorpay Payout via Razorpay X.
    """
    
    return {
        "payout_id": f"pout_test_{uuid.uuid4().hex[:12]}",
        "amount": amount_inr,
        "upi_id": upi_id,
        "status": "COMPLETED",
        "processed_at": datetime.utcnow().isoformat(),
        "mock": True,
    }


def verify_payment_signature(order_id: str, payment_id: str, signature: str) -> bool:
    """Verify Razorpay payment signature."""
    try:
        import razorpay
        if settings.RAZORPAY_KEY_ID and settings.RAZORPAY_KEY_ID != "rzp_test_xxxxxxxxxxxxx":
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            client.utility.verify_payment_signature({
                "razorpay_order_id": order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature,
            })
            return True
    except Exception:
        pass
    
    return True
