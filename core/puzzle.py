# core/puzzle.py - the N x N sliding puzzle: states, moves, heuristic, solvability, shuffle
import random


class Puzzle:
    """The N x N sliding puzzle. A state is a tuple of n*n ints, row by row, 0 = blank.

    One object per board size. It holds everything that depends on N, so the search
    algorithms never need to know the number N at all.
    """

    # Moving the blank: name -> (row change, column change).
    # The order is fixed so every run gives the same results.
    MOVES = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}

    # The move that cancels each move (used by shuffle so it never walks back).
    OPPOSITE = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}

    def __init__(self, n):
        self.n = n
        self.goal = tuple(range(1, n * n)) + (0,)
        # goal_position[tile] = (row, col). Computed once because the heuristic
        # runs for every generated node.
        self.goal_position = {tile: divmod(index, n) for index, tile in enumerate(self.goal)}

    def is_goal(self, state):
        return state == self.goal

    def neighbors(self, state):
        """Return a list of (move_name, new_state) for every legal blank move."""
        blank = state.index(0)
        row, col = divmod(blank, self.n)
        result = []
        for name, (row_change, col_change) in self.MOVES.items():
            new_row, new_col = row + row_change, col + col_change
            if 0 <= new_row < self.n and 0 <= new_col < self.n:  # stay inside the board
                target = new_row * self.n + new_col
                new_state = list(state)
                new_state[blank], new_state[target] = new_state[target], new_state[blank]
                result.append((name, tuple(new_state)))
        return result

    def manhattan(self, state):
        """Sum of (row distance + column distance) of every tile from its goal spot."""
        total = 0
        for index, tile in enumerate(state):
            if tile == 0:
                continue  # the blank is not counted
            row, col = divmod(index, self.n)
            goal_row, goal_col = self.goal_position[tile]
            total += abs(row - goal_row) + abs(col - goal_col)
        return total

    def is_solvable(self, state):
        """Can this state reach the goal? Decided by counting inversions.

        An inversion is a pair of tiles (blank ignored) that appear in the wrong order.
        A horizontal move never changes the tile order. A vertical move jumps one tile
        over n-1 other tiles, so it changes the inversion count by an odd or even
        amount depending on n:

        - Odd n (3x3, 5x5): n-1 is even, so the parity of the inversions never changes.
          The goal has 0 inversions, so a state is solvable only if its count is even.
        - Even n (2x2, 4x4, 6x6): n-1 is odd, so every vertical move flips the parity
          of the inversions. It also moves the blank one row. So (inversions + blank
          row) keeps its parity forever, and we compare it with the goal's value.
          The goal has 0 inversions and its blank in the last row (n-1).
        """
        tiles = [tile for tile in state if tile != 0]
        inversions = sum(1 for i in range(len(tiles))
                         for j in range(i + 1, len(tiles)) if tiles[i] > tiles[j])
        if self.n % 2 == 1:
            return inversions % 2 == 0
        blank_row = state.index(0) // self.n
        return (inversions + blank_row) % 2 == (self.n - 1) % 2

    def shuffle(self, moves, rng=random):
        """Walk `moves` random steps away from the goal, so the result is always solvable.

        A step never undoes the previous one (no Up right after Down). Otherwise many
        steps would cancel out and the puzzle would be easier than the user asked for.
        Pass `random.Random(seed)` as `rng` to get the same puzzle on every run.
        """
        state = self.goal
        previous_move = None
        for _ in range(moves):
            options = [(name, child) for name, child in self.neighbors(state)
                       if name != self.OPPOSITE.get(previous_move)]
            previous_move, state = rng.choice(options)
        return state

    def moves_from_path(self, path):
        """Turn a list of states into a list of blank moves like ['Up', 'Left']."""
        names = {-self.n: "Up", self.n: "Down", -1: "Left", 1: "Right"}
        return [names[after.index(0) - before.index(0)]
                for before, after in zip(path, path[1:])]
