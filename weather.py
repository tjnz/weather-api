#!/usr/bin/env python3
"""Fetch and print current weather for a given city."""

import argparse
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
USER_AGENT = "weather-api-script/1.0 (contact: 5639727+tjnz@users.noreply.github.com)"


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
    """Return (temperature_celsius, conditions) from OpenWeather."""
    resp = requests.get(
        OPENWEATHER_URL,
        params={"lat": lat, "lon": lon, "APPID": api_key, "units": "metric"},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    temp = data["main"]["temp"]
    conditions = data["weather"][0]["description"]
    return temp, conditions


def main():
    parser = argparse.ArgumentParser(description="Print current weather for a city.")
    parser.add_argument("city", help="City name to look up")
    args = parser.parse_args()

    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        sys.exit("Error: OPENWEATHER_API_KEY environment variable is not set.")

    try:
        display_name, lat, lon = geocode(args.city)
        temp, conditions = fetch_weather(lat, lon, api_key)
    except (requests.RequestException, ValueError, KeyError) as exc:
        sys.exit(f"Error: {exc}")

    print(f"City:        {display_name}")
    print(f"Coordinates: {lat:.4f}, {lon:.4f}")
    print(f"Temperature: {temp:.1f}°C")
    print(f"Conditions:  {conditions}")


if __name__ == "__main__":
    main()
