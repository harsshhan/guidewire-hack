"""Dynamic Premium Adjuster — adjusts weekly premium based on zone risk."""

import logging

logger = logging.getLogger("gigshield.ml.premium_adjuster")


class PremiumAdjuster:
    """Rule-based + linear premium adjustment model."""

    
    DISCOUNT_TIERS = [
        (0, 20, 0.25, "Very low risk zone — maximum discount"),
        (20, 35, 0.20, "Low risk zone — significant discount"),
        (35, 50, 0.12, "Moderate risk zone — standard discount"),
        (50, 65, 0.06, "Above average risk — small discount"),
        (65, 80, 0.00, "High risk zone — no discount"),
        (80, 100, -0.05, "Very high risk — risk surcharge applied"),
    ]

    def adjust(self, base_premium: float, zone_risk_score: float,
               historical_claim_rate: float = 0.15) -> dict:
        """Calculate adjusted premium based on risk score and claim history.
        
        Args:
            base_premium: Base weekly premium (₹29, ₹49, or ₹79)
            zone_risk_score: Zone risk score (0-100)
            historical_claim_rate: Historical claim rate for the zone (0-1)
        
        Returns:
            dict with adjusted_premium, discount_applied, justification
        """
        
        discount_rate = 0.0
        justification = ""
        for low, high, rate, desc in self.DISCOUNT_TIERS:
            if low <= zone_risk_score < high:
                discount_rate = rate
                justification = desc
                break

        
        
        if historical_claim_rate > 0.3:
            discount_rate = max(discount_rate - 0.05, -0.10)
            justification += " (adjusted for high claim frequency)"
        elif historical_claim_rate < 0.1:
            discount_rate = min(discount_rate + 0.03, 0.30)
            justification += " (bonus for low claim frequency)"

        discount_amount = round(base_premium * discount_rate, 2)
        adjusted_premium = round(base_premium - discount_amount, 2)

        
        adjusted_premium = max(adjusted_premium, base_premium * 0.5)

        return {
            "base_premium": base_premium,
            "adjusted_premium": adjusted_premium,
            "discount_applied": discount_amount,
            "discount_rate": round(discount_rate * 100, 1),
            "justification": justification,
        }



_adjuster = None


def get_adjuster() -> PremiumAdjuster:
    global _adjuster
    if _adjuster is None:
        _adjuster = PremiumAdjuster()
    return _adjuster
