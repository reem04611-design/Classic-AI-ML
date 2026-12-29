#!/usr/bin/env python3
import requests


def find_place(name):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": name, "count": 1}
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if "results" not in data:
        return None
    return data["results"][0]


def get_weather(place):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": "temperature_2m,relative_humidity_2m,cloud_cover,wind_speed_10m",
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()["current"]


def main():
    try:
        name = input("Location?: ").strip()
        if name == "":
            print("Error: please write a location name.")
            return

        place = find_place(name)
        if place is None:
            print("Error: location not found.")
            return

        weather = get_weather(place)
        print(f"The current weather in {place['name']} is:")
        print(f"- temperature(C): {round(weather['temperature_2m'])}")
        print(f"- humidity: {round(weather['relative_humidity_2m'])}%")
        print(f"- cloud: {round(weather['cloud_cover'])}%")
        print(f"- wind: {round(weather['wind_speed_10m'])}km/h")

    except requests.RequestException:
        print("Error: could not connect to the weather service.")
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped.")
    except Exception:
        print("Error: something went wrong.")


main()
