"""Seed script — Populates the database with mock data for demo.

Run: python -m seed
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime, timezone, timedelta
import random

from app.database import engine, SessionLocal, Base
from app.models.worker import Worker
from app.models.policy import Policy
from app.models.claim import Claim
from app.models.payout import Payout
from app.models.disruption_log import DisruptionLog


def seed():
    """Seed the database with sample data."""
    
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        
        if db.query(Worker).count() > 0:
            print("⚠️  Database already seeded. Skipping.")
            return
        
        print("🌱 Seeding GigShield database...")
        
        
        workers_data = [
            {
                "name": "Raju Kumar",
                "phone": "+919876543210",
                "city": "Delhi",
                "pincode": "110001",
                "platform": "Zomato",
                "avg_hours": 10,
                "avg_earnings": 800,
                "vehicle_type": "2-wheeler",
                "zone_risk_score": 72.5,
                "upi_id": "raju@upi",
                "firebase_uid": "dev_+919876543210",
            },
            {
                "name": "Priya Sharma",
                "phone": "+919876543211",
                "city": "Mumbai",
                "pincode": "400001",
                "platform": "Swiggy",
                "avg_hours": 8,
                "avg_earnings": 650,
                "vehicle_type": "2-wheeler",
                "zone_risk_score": 65.0,
                "upi_id": "priya@upi",
                "firebase_uid": "dev_+919876543211",
            },
            {
                "name": "Karthik R",
                "phone": "+919876543212",
                "city": "Chennai",
                "pincode": "600001",
                "platform": "Both",
                "avg_hours": 12,
                "avg_earnings": 900,
                "vehicle_type": "2-wheeler",
                "zone_risk_score": 60.3,
                "upi_id": "karthik@upi",
                "firebase_uid": "dev_+919876543212",
            },
            {
                "name": "Anil Reddy",
                "phone": "+919876543213",
                "city": "Hyderabad",
                "pincode": "500001",
                "platform": "Zomato",
                "avg_hours": 6,
                "avg_earnings": 500,
                "vehicle_type": "bicycle",
                "zone_risk_score": 48.7,
                "upi_id": "anil@upi",
                "firebase_uid": "dev_+919876543213",
            },
            {
                "name": "Sneha Patil",
                "phone": "+919876543214",
                "city": "Bangalore",
                "pincode": "560001",
                "platform": "Swiggy",
                "avg_hours": 9,
                "avg_earnings": 700,
                "vehicle_type": "2-wheeler",
                "zone_risk_score": 38.2,
                "upi_id": "sneha@upi",
                "firebase_uid": "dev_+919876543214",
            },
        ]
        
        workers = []
        for w_data in workers_data:
            worker = Worker(**w_data)
            db.add(worker)
            workers.append(worker)
        db.flush()
        
        print(f"  ✅ Added {len(workers)} workers")
        
        
        now = datetime.now(timezone.utc)
        policies_data = [
            {
                "worker_id": workers[0].id,
                "plan_type": "pro",
                "weekly_premium": 79.0,
                "adjusted_premium": 73.0,
                "max_payout": 1500.0,
                "status": "ACTIVE",
                "start_date": now - timedelta(days=2),
                "end_date": now + timedelta(days=5),
                "auto_renew": True,
            },
            {
                "worker_id": workers[1].id,
                "plan_type": "standard",
                "weekly_premium": 49.0,
                "adjusted_premium": 43.0,
                "max_payout": 900.0,
                "status": "ACTIVE",
                "start_date": now - timedelta(days=3),
                "end_date": now + timedelta(days=4),
                "auto_renew": True,
            },
            {
                "worker_id": workers[2].id,
                "plan_type": "basic",
                "weekly_premium": 29.0,
                "adjusted_premium": 26.0,
                "max_payout": 500.0,
                "status": "ACTIVE",
                "start_date": now - timedelta(days=1),
                "end_date": now + timedelta(days=6),
                "auto_renew": True,
            },
        ]
        
        policies = []
        for p_data in policies_data:
            policy = Policy(**p_data)
            db.add(policy)
            policies.append(policy)
        db.flush()
        
        print(f"  ✅ Added {len(policies)} policies")
        
        
        disruption_types = ["RAIN", "HEAT", "AQI", "RAIN", "AQI", "RAIN", "HEAT", "CURFEW", "RAIN", "AQI"]
        trigger_samples = {
            "RAIN": {"rain_1h": 22.5, "threshold": 15.0, "timestamp": "2026-03-18T14:30:00Z"},
            "HEAT": {"temp": 44.2, "threshold": 42.0, "timestamp": "2026-03-17T13:00:00Z"},
            "AQI": {"aqi": 320, "threshold": 300, "timestamp": "2026-03-16T09:00:00Z"},
            "CURFEW": {"reason": "Local bandh", "duration_hours": 8, "timestamp": "2026-03-15T06:00:00Z"},
        }
        
        claims = []
        for i in range(10):
            d_type = disruption_types[i]
            worker_idx = i % 3  
            hours = random.uniform(2, 6)
            hourly_rate = workers[worker_idx].avg_earnings / workers[worker_idx].avg_hours
            payout = min(round(hours * hourly_rate, 2), policies[worker_idx].max_payout)
            
            claim = Claim(
                worker_id=workers[worker_idx].id,
                policy_id=policies[worker_idx].id,
                disruption_type=d_type,
                trigger_data=trigger_samples.get(d_type, {}),
                disruption_hours=round(hours, 1),
                payout_amount=payout,
                status="PAID" if i < 7 else "APPROVED" if i < 9 else "PROCESSING",
                created_at=now - timedelta(days=random.randint(1, 25)),
            )
            db.add(claim)
            claims.append(claim)
        db.flush()
        
        print(f"  ✅ Added {len(claims)} claims")
        
        
        payouts = []
        for i in range(5):
            claim = claims[i]
            worker = workers[i % 3]
            payout = Payout(
                claim_id=claim.id,
                worker_id=worker.id,
                amount=claim.payout_amount,
                upi_id=worker.upi_id,
                razorpay_payout_id=f"pout_test_{random.randint(100000, 999999)}",
                status="COMPLETED",
                processed_at=claim.created_at + timedelta(minutes=15),
            )
            db.add(payout)
            payouts.append(payout)
        db.flush()
        
        print(f"  ✅ Added {len(payouts)} payouts")
        
        
        log_count = 0
        for day_offset in range(30):
            date = now - timedelta(days=day_offset)
            for pincode in ["110001", "400001", "600001", "500001", "560001"]:
                for d_type in ["RAIN", "HEAT", "AQI"]:
                    breached = random.random() > 0.75  
                    log = DisruptionLog(
                        pincode=pincode,
                        disruption_type=d_type,
                        api_data={
                            "value": random.uniform(5, 45) if d_type == "HEAT" else random.uniform(0, 35) if d_type == "RAIN" else random.randint(20, 400),
                            "source": "mock_seed",
                        },
                        threshold_breached=breached,
                        checked_at=date,
                    )
                    db.add(log)
                    log_count += 1
        
        db.commit()
        print(f"  ✅ Added {log_count} disruption logs")
        
        print("\n🎉 Database seeded successfully!")
        print(f"   Workers: {len(workers)}")
        print(f"   Policies: {len(policies)}")
        print(f"   Claims: {len(claims)}")
        print(f"   Payouts: {len(payouts)}")
        print(f"   Disruption Logs: {log_count}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
