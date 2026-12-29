#!/usr/bin/env python3
import requests

WEATHER_WORDS = ["weather", "temperature", "degrees", "humidity", "wind", "windy",
                 "cloud", "clouds", "cloudy", "sky", "rain", "raining",
                 "hot", "cold", "umbrella"]

OTHER_WORDS = ["a", "an", "the", "is", "it", "are", "be", "will", "can", "do",
               "you", "i", "me", "tell", "show", "give", "need", "what", "whats",
               "how", "hows", "about", "and", "in", "at", "of", "for", "like",
               "there", "current", "currently", "today", "tomorrow", "now",
               "right", "please", "hi", "hello", "this", "morning", "evening",
               "tonight", "outside", "does"]


def find_city(words):
    city = []
    for word in words:
        if word not in WEATHER_WORDS and word not in OTHER_WORDS:
            city.append(word)
    return " ".join(city)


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


def describe_sky(cloud):
    if cloud < 10:
        return "there are no clouds in the sky"
    if cloud < 50:
        return "there are some clouds in the sky"
    return "there are a lot of clouds in the sky"


def main():
    last_city = ""
    print("Ask me about the weather. Type exit to quit.")

    while True:
        try:
            question = input("Ask?: ").lower()
            for sign in "?!.,'":
                question = question.replace(sign, "")
            words = question.split()

            if words == []:
                continue
            if words == ["exit"]:
                break

            is_weather = False
            for word in words:
                if word in WEATHER_WORDS:
                    is_weather = True

            is_follow_up = last_city != "" and (words[0] == "and" or "about" in words[:2])

            if not is_weather and not is_follow_up:
                print("Sorry, I only answer questions about the weather.")
                continue

            city = find_city(words)
            if city == "":
                city = last_city
            if city == "":
                print("Which city? Example: weather in Paris")
                continue

            place = find_place(city)
            if place is None:
                print("Sorry, I could not find that location.")
                continue

            weather = get_weather(place)
            last_city = city

            print(f"The current weather in {place['name']} is a temperature of "
                  f"{round(weather['temperature_2m'])} degrees (C), a humidity of "
                  f"{round(weather['relative_humidity_2m'])}%, "
                  f"{describe_sky(weather['cloud_cover'])} and a wind of "
                  f"{round(weather['wind_speed_10m'])}km/h.")

        except (KeyboardInterrupt, EOFError):
            print()
            break
        except requests.RequestException:
            print("Error: could not connect to the weather service.")
        except Exception:
            print("Error: something went wrong.")


main()
