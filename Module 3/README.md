# Module 3 - Genetic Algorithms

Find 4 antenna frequencies (45.0 to 50.0) giving balanced reception.

## Run (Linux / WSL / macOS, Python 3.9+)

    chmod +x cellular_linux cellular_macos
    python3 genetic_algorithms.py
    python3 genetic_algorithms.py -p 500 -g 30 -m 0.3 -c 0.7
    python3 genetic_algorithms.py --help

## Fitness

0.5 * average + 0.5 * worst location
