import math
import random
import sys
import time

# season: (average temperature, daily swing)
SEASONS = {
    "winter": (8.0, 5.0),
    "spring": (17.0, 7.0),
    "summer": (28.0, 7.0),
    "autumn": (20.0, 6.0),
}
NUMBERS = {"1": "winter", "2": "spring", "3": "summer", "4": "autumn"}
USAGE = "Usage: python environment.py <winter|spring|summer|autumn|1-4>"


def parse_season(args):
    if len(args) != 2:
        sys.exit("Error: please provide a season.\n" + USAGE)
    season = args[1].lower()
    season = NUMBERS.get(season, season)
    if season not in SEASONS:
        sys.exit(f"Error: unknown season '{args[1]}'.\n" + USAGE)
    return season


def temperature(season, hour, noise):
    average, swing = SEASONS[season]
    # Sine wave: coldest at 03:00, hottest at 15:00
    return average + swing * math.sin(2 * math.pi * (hour - 9) / 24) + noise


def main():
    season = parse_season(sys.argv)
    hour = 0.0
    noise = 0.0
    try:
        while True:
            # Small random variation, kept between -1 and +1
            noise = max(-1.0, min(1.0, noise + random.uniform(-0.3, 0.3)))
            # flush=True sends each value through the pipe immediately
            print(f"{temperature(season, hour, noise):.2f}", flush=True)
            hour = (hour + 0.5) % 24
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    except BrokenPipeError:
        sys.stderr.close()


if __name__ == "__main__":
    main()
