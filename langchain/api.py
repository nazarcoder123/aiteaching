from datetime import datetime
import requests
from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.get("/datetime")
def get_current_datetime() -> dict[str, str]:
    """To get the current date and time"""
    return {"datetime": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")}

@app.get("/add")
def add_numbers(a: int, b: int) -> dict[str, int]:
    """To perform two numbers addition"""
    return {"result": a + b}


@app.get("/weather")
def get_weather(city: str) -> dict:
    """Get the current weather for a city."""
    try:
        r = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                         params={"name": city, "count": 1}, timeout=10)
        r.raise_for_status()
        places = r.json().get("results")
        if not places:
            raise HTTPException(status_code=404, detail=f"City not found: {city}")
        p = places[0]
        r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=10, params={
            "latitude": p["latitude"], "longitude": p["longitude"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code"})
        r.raise_for_status()
        return {"city": p["name"], "country": p.get("country"), **r.json()["current"]}
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Weather service unavailable")