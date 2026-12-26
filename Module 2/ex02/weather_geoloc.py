#!/usr/bin/env python3
"""Ex02: ask for a place name and display its current weather."""

import math
import sys

import openmeteo_requests
import requests

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
API_URL = "https://api.open-meteo.com/v1/forecast"
VARIABLES = ["temperature_2m", "relative_humidity_2m", "cloud_cover", "wind_speed_10m"]


def find_location(query):
    """Turn a name ('Paris' or 'Paris, France') into coordinates."""
    name, _, country = (part.strip() for part in query.partition(","))
    if len(name) < 2 or not any(char.isalpha() for char in name):
        raise ValueError("Please enter a valid location name.")

    params = {"name": name, "count": 10, "language": "en", "format": "json"}
    response = requests.get(GEO_URL, params=params, timeout=10)
    response.raise_for_status()
    results = response.json().get("results", [])

    if country:  # keep only the places of the requested country
        wanted = country.casefold()
        results = [
            place for place in results
            if wanted in (place.get("country", "").casefold(),
                          place.get("country_code", "").casefold())
        ]
    if not results:
        raise ValueError(f"Location '{query}' was not found.")
    return results[0]


def fetch_weather(latitude, longitude):
    """Call the API and return the four current values."""
    params = {"latitude": latitude, "longitude": longitude, "current": VARIABLES}
    client = openmeteo_requests.Client()
    current = client.weather_api(API_URL, params=params, timeout=10)[0].Current()
    values = [current.Variables(i).Value() for i in range(len(VARIABLES))]
    if not all(math.isfinite(v) for v in values):
        raise RuntimeError("No weather data is available for this location.")
    return values


def main():
    # Never crash on a character the terminal cannot display.
    sys.stdout.reconfigure(errors="replace")
    try:
        place = find_location(input("Location?: ").strip())
        temperature, humidity, cloud, wind = fetch_weather(
            place["latitude"], place["longitude"])
        print(f"The current weather in {place['name']} is:")
        print(f"- temperature(C): {temperature:.0f}")
        print(f"- humidity: {humidity:.0f}%")
        print(f"- cloud: {cloud:.0f}%")
        print(f"- wind: {wind:.0f}km/h")
        print(f"- country: {place.get('country', 'unknown')}")
    except ValueError as error:
        print(f"Input error: {error}")
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped by the user.")
    except requests.RequestException:
        print("Network error: the location service is unreachable.")
    except Exception:
        print("Error: could not get the weather. Check your connection.")


if __name__ == "__main__":
    main()
