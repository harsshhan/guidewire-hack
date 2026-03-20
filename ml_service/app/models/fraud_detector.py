"""Fraud Detector (Phase 2 stub) — rule-based GPS distance check."""

import math
import logging

logger = logging.getLogger("gigshield.ml.fraud_detector")


ZONE_CENTROIDS = {
    "110001": (28.6329, 77.2195),
    "110020": (28.5672, 77.2410),
    "400001": (18.9388, 72.8353),
    "400050": (19.0596, 72.8295),
    "600001": (13.0827, 80.2707),
    "600028": (13.0478, 80.2089),
    "560001": (12.9716, 77.5946),
    "560034": (12.9352, 77.6245),
    "500001": (17.3850, 78.4867),
    "500032": (17.4065, 78.4772),
}


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two GPS points in kilometers."""
    R = 6371  
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


class FraudDetector:
    """Rule-based fraud detector for Phase 2."""

    MAX_DISTANCE_KM = 5.0  
    MAX_HOURS_PER_DAY = 16.0  

    def check(self, worker_id: int, worker_lat: float, worker_lon: float,
              zone_pincode: str, working_hours_logged: float) -> dict:
        """Check for potential fraud indicators.
        
        Rules:
        1. If worker GPS is >5km from zone centroid → FLAG
        2. If working hours > 16 per day → FLAG
        """
        flags = []
        is_fraud = False

        
        centroid = ZONE_CENTROIDS.get(zone_pincode)
        distance_km = None
        if centroid:
            distance_km = round(haversine_distance(worker_lat, worker_lon, centroid[0], centroid[1]), 2)
            if distance_km > self.MAX_DISTANCE_KM:
                flags.append(f"Worker GPS is {distance_km}km from zone centroid (max: {self.MAX_DISTANCE_KM}km)")
                is_fraud = True

        
        if working_hours_logged > self.MAX_HOURS_PER_DAY:
            flags.append(f"Logged {working_hours_logged}hrs exceeds maximum {self.MAX_HOURS_PER_DAY}hrs")
            is_fraud = True

        return {
            "worker_id": worker_id,
            "is_fraud": is_fraud,
            "flags": flags,
            "distance_from_zone_km": distance_km,
            "working_hours_logged": working_hours_logged,
            "reason": "; ".join(flags) if flags else "No fraud indicators detected",
        }



_detector = None


def get_detector() -> FraudDetector:
    global _detector
    if _detector is None:
        _detector = FraudDetector()
    return _detector
