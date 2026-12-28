import random
import sys

GOAL = "123456780"


def print_board(state):
    print(state[0], state[1], state[2])
    print(state[3], state[4], state[5])
    print(state[6], state[7], state[8])


def get_start():
    if len(sys.argv) > 1:
        state = "".join(sys.argv[1:])
    else:
        numbers = list(GOAL)
        random.shuffle(numbers)
        state = "".join(numbers)

    if sorted(state) != sorted(GOAL):
        print("Error: use the digits 0-8, each one once.")
        sys.exit(1)
    return state


def is_solvable(state):
    tiles = state.replace("0", "")
    count = 0
    for i in range(8):
        for j in range(i + 1, 8):
            if tiles[i] > tiles[j]:
                count = count + 1
    return count % 2 == 0


def swap(state, a, b):
    cells = list(state)
    cells[a], cells[b] = cells[b], cells[a]
    return "".join(cells)


def get_next_states(state):
    empty = state.index("0")
    row = empty // 3
    col = empty % 3
    next_states = []

    if row > 0:
        next_states.append(swap(state, empty, empty - 3))
    if row < 2:
        next_states.append(swap(state, empty, empty + 3))
    if col > 0:
        next_states.append(swap(state, empty, empty - 1))
    if col < 2:
        next_states.append(swap(state, empty, empty + 1))
    return next_states


def solve(start):
    queue = [[start]]
    visited = {start}

    while queue:
        path = queue.pop(0)
        current = path[-1]

        if current == GOAL:
            return path

        for state in get_next_states(current):
            if state not in visited:
                visited.add(state)
                queue.append(path + [state])


def main():
    start = get_start()
    print("Initial state of the puzzle:")
    print_board(start)
    print("Solving the puzzle...")

    if not is_solvable(start):
        print("Puzzle is unsolvable!")
        return

    path = solve(start)
    print("Solution found in", len(path) - 1, "steps.")

    for step in range(1, len(path)):
        print(f"Step {step}:")
        print_board(path[step])


main()
