"""Generate synthetic training data for 50 Indian pincodes."""

import pandas as pd
import numpy as np
import os


PINCODES = {
    
    "110001": {"city": "Delhi", "base_rain": 12, "base_temp": 38, "base_aqi": 280, "lat": 28.63},
    "110020": {"city": "Delhi", "base_rain": 11, "base_temp": 37, "base_aqi": 270, "lat": 28.56},
    "110045": {"city": "Delhi", "base_rain": 10, "base_temp": 39, "base_aqi": 290, "lat": 28.70},
    "110085": {"city": "Delhi", "base_rain": 13, "base_temp": 38, "base_aqi": 300, "lat": 28.68},
    "110092": {"city": "Delhi", "base_rain": 11, "base_temp": 37, "base_aqi": 275, "lat": 28.65},
    
    "400001": {"city": "Mumbai", "base_rain": 22, "base_temp": 33, "base_aqi": 120, "lat": 18.93},
    "400050": {"city": "Mumbai", "base_rain": 20, "base_temp": 32, "base_aqi": 115, "lat": 19.06},
    "400053": {"city": "Mumbai", "base_rain": 25, "base_temp": 32, "base_aqi": 130, "lat": 19.12},
    "400067": {"city": "Mumbai", "base_rain": 23, "base_temp": 33, "base_aqi": 125, "lat": 19.15},
    "400070": {"city": "Mumbai", "base_rain": 21, "base_temp": 33, "base_aqi": 110, "lat": 19.05},
    
    "600001": {"city": "Chennai", "base_rain": 18, "base_temp": 36, "base_aqi": 80, "lat": 13.08},
    "600028": {"city": "Chennai", "base_rain": 17, "base_temp": 35, "base_aqi": 85, "lat": 13.05},
    "600040": {"city": "Chennai", "base_rain": 19, "base_temp": 36, "base_aqi": 90, "lat": 13.00},
    "600073": {"city": "Chennai", "base_rain": 16, "base_temp": 37, "base_aqi": 75, "lat": 12.95},
    "600096": {"city": "Chennai", "base_rain": 20, "base_temp": 35, "base_aqi": 80, "lat": 13.10},
    
    "560001": {"city": "Bangalore", "base_rain": 10, "base_temp": 28, "base_aqi": 65, "lat": 12.97},
    "560034": {"city": "Bangalore", "base_rain": 9, "base_temp": 27, "base_aqi": 60, "lat": 12.93},
    "560037": {"city": "Bangalore", "base_rain": 11, "base_temp": 28, "base_aqi": 70, "lat": 13.00},
    "560043": {"city": "Bangalore", "base_rain": 10, "base_temp": 29, "base_aqi": 68, "lat": 12.98},
    "560078": {"city": "Bangalore", "base_rain": 8, "base_temp": 27, "base_aqi": 55, "lat": 12.90},
    
    "500001": {"city": "Hyderabad", "base_rain": 14, "base_temp": 35, "base_aqi": 100, "lat": 17.38},
    "500032": {"city": "Hyderabad", "base_rain": 13, "base_temp": 34, "base_aqi": 95, "lat": 17.40},
    "500038": {"city": "Hyderabad", "base_rain": 15, "base_temp": 35, "base_aqi": 105, "lat": 17.42},
    "500072": {"city": "Hyderabad", "base_rain": 12, "base_temp": 36, "base_aqi": 110, "lat": 17.35},
    "500081": {"city": "Hyderabad", "base_rain": 14, "base_temp": 34, "base_aqi": 98, "lat": 17.37},
    
    "700001": {"city": "Kolkata", "base_rain": 18, "base_temp": 34, "base_aqi": 180, "lat": 22.57},
    "700020": {"city": "Kolkata", "base_rain": 17, "base_temp": 33, "base_aqi": 175, "lat": 22.53},
    "700032": {"city": "Kolkata", "base_rain": 19, "base_temp": 34, "base_aqi": 190, "lat": 22.55},
    "700064": {"city": "Kolkata", "base_rain": 16, "base_temp": 35, "base_aqi": 170, "lat": 22.50},
    "700091": {"city": "Kolkata", "base_rain": 20, "base_temp": 33, "base_aqi": 185, "lat": 22.60},
    
    "411001": {"city": "Pune", "base_rain": 12, "base_temp": 30, "base_aqi": 90, "lat": 18.52},
    "411038": {"city": "Pune", "base_rain": 11, "base_temp": 31, "base_aqi": 85, "lat": 18.50},
    "411041": {"city": "Pune", "base_rain": 13, "base_temp": 30, "base_aqi": 95, "lat": 18.55},
    "411045": {"city": "Pune", "base_rain": 10, "base_temp": 31, "base_aqi": 80, "lat": 18.48},
    "411057": {"city": "Pune", "base_rain": 14, "base_temp": 29, "base_aqi": 88, "lat": 18.53},
    
    "380001": {"city": "Ahmedabad", "base_rain": 8, "base_temp": 40, "base_aqi": 140, "lat": 23.02},
    "380015": {"city": "Ahmedabad", "base_rain": 7, "base_temp": 41, "base_aqi": 150, "lat": 23.00},
    "380024": {"city": "Ahmedabad", "base_rain": 9, "base_temp": 40, "base_aqi": 145, "lat": 23.05},
    "380054": {"city": "Ahmedabad", "base_rain": 6, "base_temp": 42, "base_aqi": 155, "lat": 23.08},
    "380058": {"city": "Ahmedabad", "base_rain": 8, "base_temp": 39, "base_aqi": 135, "lat": 22.98},
    
    "302001": {"city": "Jaipur", "base_rain": 6, "base_temp": 39, "base_aqi": 160, "lat": 26.91},
    "302017": {"city": "Jaipur", "base_rain": 5, "base_temp": 40, "base_aqi": 170, "lat": 26.88},
    "302020": {"city": "Jaipur", "base_rain": 7, "base_temp": 38, "base_aqi": 155, "lat": 26.93},
    "302021": {"city": "Jaipur", "base_rain": 6, "base_temp": 41, "base_aqi": 165, "lat": 26.90},
    "302033": {"city": "Jaipur", "base_rain": 4, "base_temp": 40, "base_aqi": 175, "lat": 26.85},
    
    "226001": {"city": "Lucknow", "base_rain": 10, "base_temp": 36, "base_aqi": 220, "lat": 26.84},
    "226003": {"city": "Lucknow", "base_rain": 9, "base_temp": 37, "base_aqi": 230, "lat": 26.86},
    "226010": {"city": "Lucknow", "base_rain": 11, "base_temp": 35, "base_aqi": 215, "lat": 26.88},
    "226016": {"city": "Lucknow", "base_rain": 10, "base_temp": 36, "base_aqi": 225, "lat": 26.82},
    "226022": {"city": "Lucknow", "base_rain": 8, "base_temp": 37, "base_aqi": 240, "lat": 26.80},
}

SEASONS = ["summer", "monsoon", "winter", "post_monsoon"]
VEHICLE_TYPES = ["bicycle", "2-wheeler"]
PLATFORMS = ["Zomato", "Swiggy", "Both"]


def generate_training_data(n_samples_per_pincode: int = 20) -> pd.DataFrame:
    """Generate synthetic training data for risk scoring."""
    np.random.seed(42)
    rows = []

    for pincode, info in PINCODES.items():
        for _ in range(n_samples_per_pincode):
            season = np.random.choice(SEASONS)
            vehicle = np.random.choice(VEHICLE_TYPES)
            avg_hours = np.random.uniform(4, 14)

            
            season_mult = {"summer": 1.2, "monsoon": 1.5, "winter": 1.3, "post_monsoon": 1.0}
            mult = season_mult[season]

            
            rain_risk = (info["base_rain"] * mult * np.random.uniform(0.7, 1.3)) / 30
            heat_risk = max(0, (info["base_temp"] * (1.1 if season == "summer" else 0.8) - 30)) / 15
            aqi_risk = (info["base_aqi"] * mult * np.random.uniform(0.8, 1.2)) / 500

            
            vehicle_factor = 1.3 if vehicle == "bicycle" else 1.0

            
            hours_factor = avg_hours / 10.0

            
            raw_score = (
                rain_risk * 30 +
                heat_risk * 25 +
                aqi_risk * 30 +
                hours_factor * 10 +
                vehicle_factor * 5
            )
            risk_score = min(100, max(0, raw_score + np.random.normal(0, 5)))

            rows.append({
                "pincode": pincode,
                "city": info["city"],
                "lat": info["lat"],
                "season": season,
                "vehicle_type": vehicle,
                "avg_working_hours": round(avg_hours, 1),
                "base_rain": info["base_rain"],
                "base_temp": info["base_temp"],
                "base_aqi": info["base_aqi"],
                "risk_score": round(risk_score, 1),
            })

    df = pd.DataFrame(rows)
    return df


if __name__ == "__main__":
    df = generate_training_data()
    output_path = os.path.join(os.path.dirname(__file__), "synthetic_data.csv")
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} samples → {output_path}")
    print(f"Risk score range: {df['risk_score'].min():.1f} - {df['risk_score'].max():.1f}")
    print(f"Mean risk score: {df['risk_score'].mean():.1f}")
    print(f"\nSample:\n{df.head(10)}")
