# M1: Core puzzle for any N

**Goal:** replace `puzzle.py` (hard-coded 3x3) with `core/puzzle.py`, a `Puzzle` class that works
for any N, and fix the solvability rule for even widths.

## What is hard-coded today

| Place in `puzzle.py` | Hard-coded value |
|---|---|
| `GOAL` | `(1, 2, ..., 8, 0)` |
| `parse_state` | `len(numbers) != 9`, `range(9)` (this function is removed) |
| `get_neighbors` | `divmod(blank, 3)`, `< 3` |
| `manhattan` | `// 3`, `% 3` |
| `moves_from_path` | `{-3: "Up", 3: "Down", ...}` |
| `is_solvable` | the "inversions must be even" rule is only true for **odd** widths |

## The `Puzzle` class

One object per board size. It holds everything that depends on N, so the algorithms never see the
number N at all.

```python
class Puzzle:
    """The N x N sliding puzzle. A state is a tuple of n*n ints, row by row, 0 = blank."""

    MOVES = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}

    def __init__(self, n):
        self.n = n
        self.goal = tuple(range(1, n * n)) + (0,)
        # goal_position[tile] = (row, col): computed once, used by the heuristic
        self.goal_position = {tile: divmod(i, n) for i, tile in enumerate(self.goal)}

    def is_goal(self, state): ...
    def neighbors(self, state): ...        # list of (move_name, new_state)
    def manhattan(self, state): ...
    def is_solvable(self, state): ...
    def shuffle(self, moves, rng=random): ...
    def moves_from_path(self, path): ...   # list of states -> ["Up", "Left", ...]
```

### `neighbors(state)`

Same logic as today, with `self.n` instead of `3`. Keep the order Up, Down, Left, Right so the
results are repeatable.

### `manhattan(state)`

Use `self.goal_position` instead of computing `tile - 1`. This is shorter and also faster, because
the heuristic is called for every generated node.

### `is_solvable(state)`: the fix

```python
def is_solvable(self, state):
    tiles = [t for t in state if t != 0]
    inversions = sum(1 for i in range(len(tiles))
                       for j in range(i + 1, len(tiles)) if tiles[i] > tiles[j])
    if self.n % 2 == 1:
        # Odd width: a vertical move jumps a tile over n-1 tiles (an even number),
        # so the parity of the inversions never changes. The goal has 0.
        return inversions % 2 == 0
    # Even width: every vertical move flips the inversion parity AND moves the blank
    # one row, so (inversions + blank row) keeps its parity. Compare with the goal.
    blank_row = state.index(0) // self.n
    return (inversions + blank_row) % 2 == (self.n - 1) % 2
```

The docstring should hold the explanation, because this question is likely in the defense.

### `shuffle(moves, rng=random)`

A random walk from the goal, so the result is **always solvable**. Two changes from today:

1. Do not undo the previous move (no Up right after Down). Otherwise many of the moves cancel out
   and the puzzle is easier than the user asked for.
2. Take an `rng` argument (`random.Random(seed)`), so tests and the benchmark get the same puzzles
   every run.

`shuffle` does not need `is_solvable`. `is_solvable` is still kept: it is part of the problem
formulation, and it is tested.

## Removed

- `parse_state`: the custom state input is gone.
- The module-level `GOAL`: use `puzzle.goal`.

## Tests: `tests/test_puzzle.py`

Move to **pytest** (add `pytest` to `requirements.txt`). Each check becomes a `test_` function.

- `goal` is correct for n = 2, 3, 4.
- `neighbors`: a corner has 2 moves, an edge 3, the center 4. Test on 3x3 and 4x4.
- `manhattan(goal) == 0`, plus one hand-computed example.
- **Solvability on 2x2** (easy to check by hand):
  - `(1, 0, 3, 2)` is **solvable** (1 move from the goal), even though it has 1 inversion.
  - `(0, 1, 2, 3)` is **unsolvable**, even though it has 0 inversions.
- Solvability on 4x4: the classic "14 and 15 swapped" board is unsolvable.
- `shuffle` output is always solvable: 100 random shuffles for every n in 2..6.
- `moves_from_path` gives the right names on a 4x4 path.

## Done when

- [x] `core/puzzle.py` exists and `puzzle.py` is deleted.
- [x] No `3` or `9` left that means "board size".
- [x] `pytest tests/test_puzzle.py` passes.
