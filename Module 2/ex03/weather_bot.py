#!/usr/bin/env python3
"""Ex03: a keyword-based weather chatbot (approach 1 of the subject)."""

import math
import re
import sys

import openmeteo_requests
import requests

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
API_URL = "https://api.open-meteo.com/v1/forecast"
VARIABLES = ["temperature_2m", "relative_humidity_2m", "cloud_cover",
             "wind_speed_10m", "precipitation"]

# A question is about the weather if it contains one of these words.
WEATHER_WORDS = set("""
weather temperature temp humidity humid wind windy cloud clouds cloudy sky
rain raining rainy snow snowing sunny sun hot cold warm cool degrees
forecast umbrella coat jacket
""".split())

# Words that are never part of a place name in a question.
FILLER_WORDS = WEATHER_WORDS | set("""
a an the is are was it its be will would can could should do does i we you me
my what how whats hows tell show give know check get like need want wear
take please thanks hello hi hey and or about of in at for near on to with
there here today tonight tomorrow now right currently current moment this
morning afternoon evening night week outside city town much many very
""".split())


def split_words(text):
    """'What's the weather in Paris?' -> ['Whats', 'the', ..., 'Paris']"""
    text = text.replace("'", "").replace("’", "")
    # Commas are kept as separate items, for 'Paris, France'.
    return re.findall(r"[^\W_]+(?:[-.][^\W_]+)*|,", text)


def is_filler(word):
    return word.lower() in FILLER_WORDS or word == ","


def trim(words):
    """Remove filler words from both ends only."""
    while words and is_filler(words[0]):
        words = words[1:]
    while words and is_filler(words[-1]):
        # Keep "City" in names such as "Mexico City".
        if (words[-1].lower() == "city" and len(words) > 1
                and not is_filler(words[-2])):
            break
        words = words[:-1]
    return words


def join(words):
    return " ".join(words).replace(" ,", ",")


def extract_location(words):
    """Return the place named in the question, or None."""
    lowered = [word.lower() for word in words]
    # 1) The text after a preposition, the last one first.
    for group in (("in", "at", "near"), ("for",), ("of",)):
        for i in range(len(words) - 1, -1, -1):
            if lowered[i] in group:
                place = trim(words[i + 1:])
                if place:
                    return join(place)
    # 2) No preposition ('Paris sky temperature'): take the unknown words.
    runs, run = [], []
    for word in words + [None]:
        if word is not None and (not is_filler(word) or (word == "," and run)):
            run.append(word)
        elif run:
            runs.append(trim(run))
            run = []
    return join(runs[-1]) if runs else None


def find_location(query):
    """Turn a name ('Paris' or 'Paris, France') into coordinates."""
    name, _, country = (part.strip() for part in query.partition(","))
    if len(name) < 2 or not any(char.isalpha() for char in name):
        raise ValueError("Please give me a valid location name.")

    # "Amman city" is retried as "Amman" if the full name is unknown.
    shorter = re.sub(r"\s+city$", "", name, flags=re.IGNORECASE)
    for candidate in dict.fromkeys([name, shorter]):
        params = {"name": candidate, "count": 10, "language": "en",
                  "format": "json"}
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
        if results:
            return results[0]
    raise ValueError(f"Sorry, I could not find '{query}'.")


def fetch_weather(latitude, longitude):
    params = {"latitude": latitude, "longitude": longitude, "current": VARIABLES}
    client = openmeteo_requests.Client()
    current = client.weather_api(API_URL, params=params, timeout=10)[0].Current()
    values = [current.Variables(i).Value() for i in range(len(VARIABLES))]
    if not all(math.isfinite(v) for v in values):
        raise RuntimeError("no weather data for this location")
    return values


def describe_clouds(cover):
    if cover < 10:
        return "there are no clouds in the sky"
    if cover < 40:
        return "there are a few clouds in the sky"
    if cover < 70:
        return "the sky is partly cloudy"
    return "there are a lot of clouds in the sky"


def build_answer(name, values):
    temperature, humidity, cloud, wind, precipitation = values
    rain = ("There is some precipitation right now." if precipitation > 0
            else "There is no precipitation right now.")
    return (f"The current weather in {name} is a temperature of "
            f"{temperature:.0f} degrees (C), a humidity of {humidity:.0f}%, "
            f"{describe_clouds(cloud)} and a wind of {wind:.0f}km/h. {rain}")


class WeatherBot:
    """Keeps the last location, to understand follow-up questions."""

    def __init__(self):
        self.last_location = None

    def reply(self, question):
        words = split_words(question)
        lowered = [word.lower() for word in words]
        is_weather = any(word in WEATHER_WORDS for word in lowered)
        is_follow_up = self.last_location is not None and (
            lowered[:1] == ["and"]
            or lowered[:2] in (["what", "about"], ["how", "about"]))

        if not (is_weather or is_follow_up):
            return ("Sorry, I can only answer questions about the weather. "
                    "Example: What is the weather in Paris?")

        location = extract_location(words) or self.last_location
        if location is None:
            return "Which location? Example: What is the weather in Paris?"

        place = find_location(location)
        values = fetch_weather(place["latitude"], place["longitude"])
        self.last_location = location
        answer = build_answer(place["name"], values)
        if "tomorrow" in lowered:
            answer = "I only know the current weather, not tomorrow's. " + answer
        return answer


def main():
    sys.stdout.reconfigure(errors="replace")
    bot = WeatherBot()
    print("Ask me about the weather. Type 'exit' to quit.")
    while True:
        try:
            question = input("Ask?: ").strip()
            if question.lower() in ("exit", "quit", "bye"):
                break
            if question:
                print(bot.reply(question))
        except (KeyboardInterrupt, EOFError):
            print()
            break
        except ValueError as error:
            print(error)
        except requests.RequestException:
            print("Network error: the location service is unreachable.")
        except Exception:  # the chat must survive any error
            print("Sorry, I could not get the weather. Please try again.")
    print("Goodbye!")


if __name__ == "__main__":
    main()
