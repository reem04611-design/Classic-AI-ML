#!/usr/bin/env python3
"""Exercise 01: find the shortest solution with DFS + Branch and Bound."""
import random
import sys

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
MAX_MOVES = 31  # The hardest 8-puzzle needs 31 moves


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


def distance(state):
    """Manhattan distance: the minimum number of moves still needed."""
    total = 0
    for index, tile in enumerate(state):
        if tile != 0:

cat > "Module 1/ex01/puzzle_solver_ad.py" << 'EOF'
#!/usr/bin/env python3
"""Exercise 01: find the shortest solution with DFS + Branch and Bound."""
import random
import sys

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)
MAX_MOVES = 31  # The hardest 8-puzzle needs 31 moves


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


def distance(state):
    """Manhattan distance: the minimum number of moves still needed."""
    total = 0
    for index, tile in enumerate(state):
        if tile != 0:
            row, col = divmod(index, 3)
            goal_row, goal_col = divmod(tile - 1, 3)
            total += abs(row - goal_row) + abs(col - goal_col)
    return total


def solve(start):
    """Explore the paths depth first and keep the shortest one."""
    best_length = MAX_MOVES
    best_path = []
    reached = {}  # state -> fewest moves used to reach it
    path = []

    def search(state):
        nonlocal best_length, best_path
        moves = len(path)
        # Cut the branch if it cannot beat the best solution
        if moves + distance(state) > best_length:
            return
        if state == GOAL:
            best_length = moves
            best_path = path.copy()
            print(f"Solving in {moves} moves", flush=True)
            return
        if moves >= reached.get(state, MAX_MOVES + 1):
            return
        reached[state] = moves
        for next_state in neighbors(state):
            path.append(next_state)
            search(next_state)
            path.pop()

    search(start)
    return best_path


def main():
    start = read_state(sys.argv[1:])
    print("Initial state of the puzzle:")
    print_state(start)
    print("Solving the puzzle...")
    if not is_solvable(start):
        print("Puzzle is unsolvable!")
        return
    path = solve(start)
    print(f"Shortest path found: {len(path)} moves")
    for number, state in enumerate(path, 1):
        print(f"Step {number}:")
        print_state(state)


if __name__ == "__main__":
    main()
