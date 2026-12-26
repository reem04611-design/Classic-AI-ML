#!/usr/bin/env python3
"""Optimize 4 antenna frequencies with a genetic algorithm."""

import argparse
import os
import platform
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

LOW, HIGH = 45.0, 50.0
GENES = 4
LOCATIONS = ("dorms", "kitchen", "showers", "cluster", "entrance")


def random_gene():
    return round(random.uniform(LOW, HIGH), 2)


def random_individual():
    return tuple(random_gene() for _ in range(GENES))


def initial_population(size):
    return [random_individual() for _ in range(size)]


def evaluate(binary, individual):
    """Run the binary once and return the 5 reliability indices."""
    args = [binary] + [f"{gene:.2f}" for gene in individual]
    result = subprocess.run(args, capture_output=True, text=True,
                            check=True, timeout=10)
    values = {}
    for line in result.stdout.splitlines():
        name, sep, value = line.partition(":")
        if sep:
            values[name.strip()] = float(value)
    return tuple(values[name] for name in LOCATIONS)


def fitness(scores):
    """Half average (overall quality), half worst location (balance)."""
    return 0.5 * sum(scores) / len(scores) + 0.5 * min(scores)


def evaluate_population(binary, population, cache, pool):
    """Evaluate only unseen individuals, then rank best first."""
    new = list({ind for ind in population if ind not in cache})
    for ind, scores in zip(new, pool.map(lambda i: evaluate(binary, i), new)):
        cache[ind] = scores
    return sorted(population, key=lambda i: fitness(cache[i]), reverse=True)


def select(ranked, cache, size):
    """Tournament selection: the fittest of `size` random individuals."""
    contenders = random.sample(ranked, min(size, len(ranked)))
    return max(contenders, key=lambda i: fitness(cache[i]))


def crossover(parent_a, parent_b, rate):
    """Blend crossover: each child gene is near or between the parents."""
    if random.random() >= rate:
        return parent_a
    child = []
    for a, b in zip(parent_a, parent_b):
        mix = random.uniform(-0.25, 1.25)
        child.append(round(min(HIGH, max(LOW, a + mix * (b - a))), 2))
    return tuple(child)


def mutate(individual, rate, strategy):
    """Change each gene with probability `rate`."""
    genes = []
    for gene in individual:
        if random.random() < rate:
            if strategy == "reset":
                gene = random_gene()
            else:
                gene += random.gauss(0, 0.2)
                gene = round(min(HIGH, max(LOW, gene)), 2)
        genes.append(gene)
    return tuple(genes)


def next_generation(ranked, cache, opts):
    """Elites + random newcomers + children, with a stable size."""
    size = opts.population
    new = ranked[:min(opts.elite, size)]
    immigrants = min(int(size * opts.immigrants), size - len(new))
    new += [random_individual() for _ in range(immigrants)]
    while len(new) < size:
        parent_a = select(ranked, cache, opts.tournament)
        parent_b = select(ranked, cache, opts.tournament)
        child = crossover(parent_a, parent_b, opts.crossover_rate)
        new.append(mutate(child, opts.mutation_rate, opts.mutation))
    return new


def describe(individual, scores):
    freqs = " ".join(f"{gene:.2f}" for gene in individual)
    places = " ".join(f"{n}={s:.3f}" for n, s in zip(LOCATIONS, scores))
    return f"[{freqs}] fitness={fitness(scores):.3f} | {places}"


def default_binary():
    name = "cellular_macos" if platform.system() == "Darwin" \
        else ("cellular.exe" if os.name == "nt" else "cellular_linux")
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), name)


def positive_int(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def ratio(text):
    value = float(text)
    if not 0.0 <= value <= 1.0:
        raise argparse.ArgumentTypeError("must be between 0 and 1")
    return value


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("-p", "--population", type=positive_int, default=1000)
    p.add_argument("-g", "--generations", type=positive_int, default=100)
    p.add_argument("-m", "--mutation-rate", type=ratio, default=0.2)
    p.add_argument("-c", "--crossover-rate", type=ratio, default=0.8)
    p.add_argument("--mutation", choices=("gauss", "reset"), default="gauss")
    p.add_argument("--elite", type=positive_int, default=10)
    p.add_argument("--tournament", type=positive_int, default=3)
    p.add_argument("--immigrants", type=ratio, default=0.05)
    p.add_argument("--seed", type=int, help="repeat the same run")
    p.add_argument("--binary", default=default_binary())
    return p.parse_args()


def run(opts, pool):
    cache = {}
    population = initial_population(opts.population)
    best = None
    for generation in range(1, opts.generations + 1):
        ranked = evaluate_population(opts.binary, population, cache, pool)
        top = ranked[0]
        if best is None or fitness(cache[top]) > fitness(cache[best]):
            best = top
        print(f"Gen {generation:4d} {describe(top, cache[top])}", flush=True)
        if generation < opts.generations:
            population = next_generation(ranked, cache, opts)
    print("\nBest settings found:")
    print(describe(best, cache[best]))


def main():
    opts = parse_args()
    random.seed(opts.seed)
    if not os.path.isfile(opts.binary):
        sys.exit(f"Error: binary not found: {opts.binary}")
    pool = ThreadPoolExecutor(max_workers=os.cpu_count() or 1)
    try:
        run(opts, pool)
    except KeyboardInterrupt:
        sys.exit("\nStopped by user.")
    except (OSError, subprocess.SubprocessError, KeyError, ValueError) as err:
        sys.exit(f"Error: cannot evaluate with {opts.binary}: {err}")
    finally:
        pool.shutdown(cancel_futures=True)


if __name__ == "__main__":
    main()
