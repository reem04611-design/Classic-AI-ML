import math
import sys

USAGE = "Usage: python expert_system.py [min_temp max_temp]"
DEFAULTS = (20.0, 22.0)
POWER = 1.0        # degrees added/removed by the AC each step
MIN_DRIFT = 0.25   # minimum natural move toward outside
MAX_DRIFT = 0.75   # always weaker than the AC


def parse_thresholds(args):
    if len(args) == 1:
        return DEFAULTS
    if len(args) != 3:
        sys.exit("Error: give two thresholds or none.\n" + USAGE)
    try:
        low, high = float(args[1]), float(args[2])
    except ValueError:
        sys.exit("Error: thresholds must be numbers.\n" + USAGE)
    if not (math.isfinite(low) and math.isfinite(high) and low < high):
        sys.exit("Error: min_temp must be lower than max_temp.\n" + USAGE)
    return low, high


def drift(indoor, outside):
    """Heat leaks through the walls: move indoor toward outside."""
    gap = outside - indoor
    step = max(MIN_DRIFT, min(MAX_DRIFT, abs(gap) * 0.05))
    step = min(step, abs(gap))  # never overshoot outside
    return indoor + math.copysign(step, gap)


def next_action(action, indoor, low, high):
    """The expert system rules (a 3-state machine)."""
    target = (low + high) / 2
    if indoor < low:
        return "heating"
    if indoor > high:
        return "cooling"
    if action == "heating" and indoor < target:
        return "heating"
    if action == "cooling" and indoor > target:
        return "cooling"
    return "nothing"


def apply_action(indoor, action):
    if action == "heating":
        return indoor + POWER
    if action == "cooling":
        return indoor - POWER
    return indoor


def main():
    low, high = parse_thresholds(sys.argv)
    indoor = None
    action = "nothing"
    try:
        for line in sys.stdin:
            try:
                outside = float(line)
                if not math.isfinite(outside):
                    raise ValueError
            except ValueError:
                print(f"Ignored invalid input: {line.strip()!r}", file=sys.stderr)
                continue
            if indoor is None:  # first value: indoor equals outdoor
                indoor = outside
            indoor = drift(indoor, outside)
            action = next_action(action, indoor, low, high)
            indoor = apply_action(indoor, action)
            print(f"{outside:.2f} - {action} - {indoor:.2f}", flush=True)
    except KeyboardInterrupt:
        pass
    except BrokenPipeError:
        sys.stderr.close()


if __name__ == "__main__":
    main()
