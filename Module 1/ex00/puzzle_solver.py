#!/usr/bin/env python3
"""Exercise 00: solve the 3x3 sliding puzzle with Breadth-First Search."""
import random
import sys
from collections import deque

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def read_state(args):
    """Return the state given on the command line, or a random one."""
    if not args:
        return tuple(random.sample(range(9), 9))
    text = "".join(args).replace(" ", "").replace(",", "")
    if sorted(text) != list("012345678"):
        sys.exit("Error: enter the digits 0-8, each one exactly once.")
    return tuple(int(char) for char in text)


def print_state(state):
    for row in range(0, 9, 3):
        print(*state[row:row + 3])


def is_solvable(state):
    """On a 3x3 board, an even number of inversions means solvable."""
    tiles = [tile for tile in state if tile != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions % 2 == 0


def neighbors(state):
    """Yield every state reachable with one move."""
    empty = state.index(0)
    row, col = divmod(empty, 3)
    for d_row, d_col in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        new_row, new_col = row + d_row, col + d_col
        if 0 <= new_row < 3 and 0 <= new_col < 3:
            target = new_row * 3 + new_col
            board = list(state)
            board[empty], board[target] = board[target], board[empty]
            yield tuple(board)


def solve(start):
    """BFS: explore level by level and return the list of steps."""
    queue = deque([start])
    parent = {start: None}
    while queue:
        state = queue.popleft()
        if state == GOAL:
            path = []
            while state != start:
                path.append(state)
                state = parent[state]
            return path[::-1]
        for next_state in neighbors(state):
            if next_state not in parent:
                parent[next_state] = state
                queue.append(next_state)
    return None


def main():
    start = read_state(sys.argv[1:])
    print("Initial state of the puzzle:")
    print_state(start)
    print("Solving the puzzle...")
    if not is_solvable(start):
        print("Puzzle is unsolvable!")
        return
    path = solve(start)
    print(f"Solution found in {len(path)} steps.")
    for number, state in enumerate(path, 1):
        print(f"Step {number}:")
        print_state(state)


if __name__ == "__main__":
    main()
