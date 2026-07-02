#!/usr/bin/env python3
"""FastAPI app exposing current weather for a given city.

Run with:  uvicorn weather:app --reload
Then open:  http://127.0.0.1:8000/weather/London
"""

import os

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

load_dotenv()

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
USER_AGENT = "weather-api-script/1.0 (contact: 5639727+tjnz@users.noreply.github.com)"

app = FastAPI(title="Weather API")


def geocode(city):
    """Return (display_name, lat, lon) for a city using Nominatim."""
    resp = requests.get(
        NOMINATIM_URL,
        params={"q": city, "format": "json", "limit": 1},
        headers={"User-Agent": USER_AGENT},
        timeout=10,
    )
    resp.raise_for_status()
    results = resp.json()
    if not results:
        raise ValueError(f"No location found for '{city}'")
    top = results[0]
    return top["display_name"], float(top["lat"]), float(top["lon"])


def fetch_weather(lat, lon, api_key):
    """Return (temperature_fahrenheit, conditions) from OpenWeather."""
    resp = requests.get(
        OPENWEATHER_URL,
        params={"lat": lat, "lon": lon, "appid": api_key, "units": "imperial"},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    temp = data["main"]["temp"]
    conditions = data["weather"][0]["description"]
    return temp, conditions


@app.get("/weather/{city}")
def get_weather(city: str):
    """Return current weather for the given city as JSON."""
    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENWEATHER_API_KEY environment variable is not set.",
        )

    try:
        display_name, lat, lon = geocode(city)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except requests.RequestException as exc:
        raise HTTPException(status_code=502, detail=f"Geocoding failed: {exc}") from exc

    try:
        temp, conditions = fetch_weather(lat, lon, api_key)
    except requests.RequestException as exc:
        raise HTTPException(
            status_code=502, detail=f"Weather lookup failed: {exc}"
        ) from exc

    return {
        "city": display_name,
        "coordinates": {"lat": round(lat, 4), "lon": round(lon, 4)},
        "temperature_fahrenheit": round(temp, 1),
        "conditions": conditions,
    }
