"""OpenWeatherMap API client."""

import httpx
from app.config import get_settings

settings = get_settings()


CITY_COORDS = {
    "Chennai": {"lat": 13.0827, "lon": 80.2707},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946},
    "Delhi": {"lat": 28.6139, "lon": 77.2090},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639},
    "Pune": {"lat": 18.5204, "lon": 73.8567},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873},
    "Lucknow": {"lat": 26.8467, "lon": 80.9462},
}


PINCODE_CITY_MAP = {
    "600001": "Chennai",
    "600028": "Chennai",
    "400001": "Mumbai",
    "400050": "Mumbai",
    "560001": "Bangalore",
    "560034": "Bangalore",
    "110001": "Delhi",
    "110020": "Delhi",
    "500001": "Hyderabad",
    "500032": "Hyderabad",
}


def get_coords_for_pincode(pincode: str) -> dict:
    """Get lat/lon for a pincode."""
    city = PINCODE_CITY_MAP.get(pincode)
    if city and city in CITY_COORDS:
        return CITY_COORDS[city]
    
    return CITY_COORDS["Delhi"]


async def get_current_weather(pincode: str) -> dict:
    """Get current weather data from OpenWeatherMap."""
    coords = get_coords_for_pincode(pincode)
    api_key = settings.OPENWEATHERMAP_API_KEY

    if not api_key or api_key == "your_openweathermap_api_key_here":
        
        return _mock_weather_data(pincode)

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": coords["lat"],
        "lon": coords["lon"],
        "appid": api_key,
        "units": "metric",
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return _mock_weather_data(pincode)


async def get_air_pollution(pincode: str) -> dict:
    """Get air pollution data from OpenWeatherMap Air Pollution API."""
    coords = get_coords_for_pincode(pincode)
    api_key = settings.OPENWEATHERMAP_API_KEY

    if not api_key or api_key == "your_openweathermap_api_key_here":
        return _mock_aqi_data(pincode)

    url = "http://api.openweathermap.org/data/2.5/air_pollution"
    params = {
        "lat": coords["lat"],
        "lon": coords["lon"],
        "appid": api_key,
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            aqi_value = data.get("list", [{}])[0].get("main", {}).get("aqi", 1)
            
            aqi_map = {1: 25, 2: 75, 3: 150, 4: 250, 5: 400}
            return {
                "aqi": aqi_map.get(aqi_value, 50),
                "raw_data": data,
            }
        except Exception:
            return _mock_aqi_data(pincode)


def _mock_weather_data(pincode: str) -> dict:
    """Generate mock weather data for testing."""
    import random
    city = PINCODE_CITY_MAP.get(pincode, "Delhi")
    base_temp = {"Chennai": 34, "Mumbai": 32, "Bangalore": 28, "Delhi": 38, "Hyderabad": 35}
    temp = base_temp.get(city, 30) + random.uniform(-3, 5)
    rain_chance = random.random()
    rain_1h = random.uniform(5, 25) if rain_chance > 0.6 else random.uniform(0, 5)

    return {
        "main": {"temp": round(temp, 1), "humidity": random.randint(40, 90)},
        "rain": {"1h": round(rain_1h, 1)} if rain_1h > 0 else {},
        "wind": {"speed": round(random.uniform(1, 15), 1)},
        "weather": [{"main": "Rain" if rain_1h > 10 else "Clouds", "description": "moderate rain" if rain_1h > 10 else "scattered clouds"}],
        "name": city,
        "mock": True,
    }


def _mock_aqi_data(pincode: str) -> dict:
    """Generate mock AQI data."""
    import random
    city = PINCODE_CITY_MAP.get(pincode, "Delhi")
    base_aqi = {"Chennai": 80, "Mumbai": 120, "Bangalore": 70, "Delhi": 280, "Hyderabad": 100}
    aqi = base_aqi.get(city, 100) + random.randint(-30, 80)
    return {"aqi": max(10, min(500, aqi)), "mock": True}
