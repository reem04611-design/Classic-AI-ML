#!/usr/bin/env python3
import requests

try:
    latitude = float(input("Latitude?: "))
    longitude = float(input("Longitude?: "))

    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        print("Error: latitude or longitude is out of range.")
    else:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,cloud_cover,wind_speed_10m",
        }
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        current = response.json()["current"]

        print("The current weather for this location is:")
        print(f"- temperature(C): {current['temperature_2m']:.0f}")
        print(f"- humidity: {current['relative_humidity_2m']:.0f}%")
        print(f"- cloud: {current['cloud_cover']:.0f}%")
        print(f"- wind: {current['wind_speed_10m']:.0f}km/h")

except requests.RequestException:
    print("Error: could not connect to the weather service.")
except ValueError:
    print("Error: please enter numbers only.")
except (KeyboardInterrupt, EOFError):
    print("\nProgram stopped.")
except Exception:
    print("Error: something went wrong.")
