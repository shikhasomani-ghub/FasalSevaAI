from fastapi import APIRouter, Query
import requests
from config.settings import STORAGE_TEMP_OFFSET, STORAGE_HUMIDITY_OFFSET

router = APIRouter(tags=["weather"])

@router.get("/weather-storage")
async def get_weather_storage(lat: float = Query(...), lng: float = Query(...)):
    """
    Fetches real outdoor weather via Open-Meteo (free, no API key)
    then applies storage standardization offsets
    """
    try:
        # Open-Meteo — completely free, no key needed
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lng,
            "current": "temperature_2m,relative_humidity_2m",
            "forecast_days": 1
        }
        r = requests.get(url, params=params, timeout=8)
        data = r.json()

        outdoor_temp = data["current"]["temperature_2m"]
        outdoor_humidity = data["current"]["relative_humidity_2m"]

        # Apply storage standardization
        storage_temp = round(outdoor_temp + STORAGE_TEMP_OFFSET, 1)
        storage_humidity = min(100, round(outdoor_humidity + STORAGE_HUMIDITY_OFFSET, 1))

        return {
            "outdoor": {
                "temp": outdoor_temp,
                "humidity": outdoor_humidity
            },
            "storage": {
                "temp": storage_temp,
                "humidity": storage_humidity,
                "note": f"Storage estimate: outdoor +{STORAGE_TEMP_OFFSET}°C, +{STORAGE_HUMIDITY_OFFSET}% humidity"
            },
            "source": "Open-Meteo (free real-time weather)"
        }

    except Exception as e:
        return {
            "outdoor": {"temp": 28.0, "humidity": 70.0},
            "storage": {"temp": 33.0, "humidity": 78.0},
            "error": str(e),
            "source": "Fallback values (weather API failed)"
        }
