import pandas as pd
import requests

URL = "https://api.open-meteo.com/v1/forecast"


class WeatherError(Exception):
    """Raised when we cannot get usable weather data."""


def fetch_weather(latitude, longitude):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,precipitation",
        "hourly": "precipitation",
        "past_days": 1,
        "forecast_days": 3,
        "timezone": "auto",
    }
    try:
        response = requests.get(URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        current = data["current"]
        hourly = pd.DataFrame(data["hourly"])
        hourly["time"] = pd.to_datetime(hourly["time"])
        now = pd.to_datetime(current["time"])

        past = hourly[hourly["time"] <= now].tail(24)["precipitation"]
        upcoming = hourly[hourly["time"] > now]
        next_6 = upcoming.head(6)["precipitation"]

        if past.isna().any() or next_6.isna().any():
            raise WeatherError("Rainfall data is incomplete.")

        return {
            "time": now,
            "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "rain_now": current["precipitation"],
            "rain_past_24h": float(past.sum()),
            "rain_next_6h": float(next_6.sum()),
            "hourly": list(past) + list(next_6),
            "forecast": upcoming.head(48),
        }
    except (requests.RequestException, ValueError, KeyError) as error:
        raise WeatherError(f"Could not get weather data: {error}") from error