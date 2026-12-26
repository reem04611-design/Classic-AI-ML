#!/usr/bin/env python3
"""Ex01: ask for coordinates and display the current weather."""

import math

import openmeteo_requests

API_URL = "https://api.open-meteo.com/v1/forecast"
# The order matters: values are read back by their position in this list.
VARIABLES = ["temperature_2m", "relative_humidity_2m", "cloud_cover", "wind_speed_10m"]


def read_coordinate(label, limit):
    """Ask for one coordinate and check that it is a number in range."""
    text = input(f"{label}?: ").strip()
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"{label} must be a number, got '{text}'.") from None
    # float() also accepts "nan" and "inf", so reject them here.
    if not math.isfinite(value) or not -limit <= value <= limit:
        raise ValueError(f"{label} must be between -{limit} and {limit}.")
    return value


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
    try:
        latitude = read_coordinate("Latitude", 90)
        longitude = read_coordinate("Longitude", 180)
        temperature, humidity, cloud, wind = fetch_weather(latitude, longitude)
        print("The current weather for this location is:")
        print(f"- temperature(C): {temperature:.0f}")
        print(f"- humidity: {humidity:.0f}%")
        print(f"- cloud: {cloud:.0f}%")
        print(f"- wind: {wind:.0f}km/h")
    except ValueError as error:
        print(f"Input error: {error}")
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped by the user.")
    except Exception:  # network, API or unexpected errors
        print("Error: could not get the weather. Check your connection.")


if __name__ == "__main__":
    main()
