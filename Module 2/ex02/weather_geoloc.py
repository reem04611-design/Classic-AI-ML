#!/usr/bin/env python3
import requests

try:
    location = input("Location?: ").strip()

    if len(location) < 2 or location.isdigit():
        print("Error: please enter a location name.")
    else:
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {"name": location, "count": 1}
        geo_response = requests.get(geo_url, params=geo_params, timeout=10)
        geo_response.raise_for_status()
        results = geo_response.json().get("results")

        if not results:
            print("Error: location not found.")
        else:
            place = results[0]
            url = "https://api.open-meteo.com/v1/forecast"
            params = {
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,relative_humidity_2m,cloud_cover,wind_speed_10m",
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            current = response.json()["current"]

            print(f"The current weather in {place['name']} is:")
            print(f"- temperature(C): {current['temperature_2m']:.0f}")
            print(f"- humidity: {current['relative_humidity_2m']:.0f}%")
            print(f"- cloud: {current['cloud_cover']:.0f}%")
            print(f"- wind: {current['wind_speed_10m']:.0f}km/h")

except requests.RequestException:
    print("Error: could not connect to the weather service.")
except (KeyboardInterrupt, EOFError):
    print("\nProgram stopped.")
except Exception:
    print("Error: something went wrong.")
