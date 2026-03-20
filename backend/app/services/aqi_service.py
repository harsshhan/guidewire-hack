"""IQAir AQI API client."""

import httpx
from app.config import get_settings
from app.services.weather_service import get_coords_for_pincode, _mock_aqi_data

settings = get_settings()


async def get_aqi_iqair(pincode: str) -> dict:
    """Get AQI data from IQAir API."""
    coords = get_coords_for_pincode(pincode)
    api_key = settings.IQAIR_API_KEY

    if not api_key or api_key == "your_iqair_api_key_here":
        return _mock_aqi_data(pincode)

    url = "http://api.airvisual.com/v2/nearest_city"
    params = {
        "lat": coords["lat"],
        "lon": coords["lon"],
        "key": api_key,
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            aqi = data.get("data", {}).get("current", {}).get("pollution", {}).get("aqius", 50)
            return {"aqi": aqi, "raw_data": data}
        except Exception:
            return _mock_aqi_data(pincode)
