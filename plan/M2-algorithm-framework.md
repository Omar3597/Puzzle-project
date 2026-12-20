# M2: Algorithm framework, and moving the existing algorithms

**Goal:** create the `algorithms/` package, put the shared machinery in `base.py`, and move BFS,
A*, IDA* and Hill Climbing into their category files. **No new algorithm yet.** At the end, the 4
algorithms give the same results as before.

## Why a framework

Today every algorithm repeats the same lines: start a timer, count `expanded`, fill `explored` up
to 200, build the result dict. Adding limits and Cancel would mean adding even more repeated lines
to 7 functions. Instead, that work moves to one place, and each algorithm keeps only its search
logic.

## `algorithms/base.py`

### `LimitReached`

```python
class LimitReached(Exception):
    """Raised inside a search when the node limit, time limit or Cancel is hit."""
```

### `SearchStats`

Passed to every algorithm. The algorithm calls `stats.expand(state)` once each time it expands a
node, and nothing else.

```python
MAX_NODES = 300_000     # above 181,440 = every solvable 3x3 state
MAX_SECONDS = 15
MAX_EXPLORED = 200      # states kept for the "searching" animation

class SearchStats:
    def __init__(self, max_nodes=MAX_NODES, max_seconds=MAX_SECONDS, cancel_event=None):
        self.expanded = 0
        self.explored = []
        ...

    def expand(self, state):
        """Count one expansion; stop the search if a limit is hit."""
        self.expanded += 1
        if len(self.explored) < MAX_EXPLORED:
            self.explored.append(state)
        if self.expanded > self.max_nodes:
            raise LimitReached(f"Node limit reached ({self.max_nodes:,})")
        # Checking an Event is cheap, so Cancel reacts on every node
        if self.cancel_event is not None and self.cancel_event.is_set():
            raise LimitReached("Cancelled")
        # Reading the clock is slow, so only every 1000 nodes
        if self.expanded % 1000 == 0:
            if time.perf_counter() - self.start > self.max_seconds:
                raise LimitReached(f"Time limit reached ({self.max_seconds} s)")
```

### `SearchResult`

A dataclass instead of today's dict, so fields have names and the editor can complete them.

```python
@dataclass
class SearchResult:
    path: list            # states from start to where the search ended
    solved: bool
    message: str          # "Solved", "No solution", "Stuck at local optimum", "Node limit reached ..."
    expanded_nodes: int
    time: float           # seconds, algorithm only (no animation)
    explored: list        # first MAX_EXPLORED expanded states
```

### `run_algorithm`

The **only** function the GUI, the tests and the benchmark call.

```python
def run_algorithm(algorithm, puzzle, start, cancel_event=None, **limits):
    stats = SearchStats(cancel_event=cancel_event, **limits)
    try:
        path, message = algorithm(puzzle, start, stats)
    except LimitReached as stop:
        path, message = [start], str(stop)
    return SearchResult(
        path=path,
        solved=path[-1] == puzzle.goal,
        message=message,
        expanded_nodes=stats.expanded,
        time=time.perf_counter() - stats.start,
        explored=stats.explored,
    )
```

### `build_path(parents, state)`

Same as today: follow parent links back, then reverse.

## The algorithm contract

Every algorithm has **the same signature** and returns **`(path, message)`**:

```python
def bfs(puzzle, start, stats):
    """Breadth-First Search: expands the shallowest node first (FIFO queue).
    Complete: yes. Optimal: yes (every move costs 1).
    Time and space: O(b^d), it keeps every generated state."""
    frontier = deque([start])
    parents = {start: None}          # also the visited set
    while frontier:
        state = frontier.popleft()
        stats.expand(state)
        if puzzle.is_goal(state):
            return build_path(parents, state), "Solved"
        for _, child in puzzle.neighbors(state):
            if child not in parents:
                parents[child] = state
                frontier.append(child)
    return [start], "No solution"
```

That is the whole of BFS: no timer, no counters, no result dict.

## Moving the 4 existing algorithms

| Algorithm | Goes to | Changes |
|---|---|---|
| `bfs` | `uninformed.py` | contract above |
| `astar` | `informed.py` | contract; `puzzle.manhattan`; keep the `counter` tie-breaker and the `best_g` stale-entry skip |
| `idastar` | `memory_bounded.py` | contract; replace `if nxt in path` (O(depth) list scan) with a `set` of the states on the current path |
| `hill_climbing` | `local_search.py` | contract; returns `(path, "Stuck at local optimum")` when stuck |

## `algorithms/__init__.py`: the registry

The GUI builds its menu and charts from this list, so a new algorithm is **one function plus one
line here**.

```python
@dataclass(frozen=True)
class AlgorithmInfo:
    name: str         # shown in the menu: "A* (Manhattan)"
    short: str        # shown under the chart bars: "A*"
    category: str     # "Uninformed", "Informed", "Memory-bounded", "Local search"
    function: Callable

ALGORITHMS = [
    AlgorithmInfo("BFS", "BFS", "Uninformed", bfs),
    AlgorithmInfo("A* (Manhattan)", "A*", "Informed", astar),
    AlgorithmInfo("IDA* (Manhattan)", "IDA*", "Memory-bounded", idastar),
    AlgorithmInfo("Hill Climbing", "HC", "Local search", hill_climbing),
]
```

The list order is the menu order: group by category, in lecture order.

## Tests: `tests/test_algorithms.py`

- **Same optimal cost:** BFS, A* and IDA* give the same path length on fixed puzzles (2x2, 3x3,
  easy 4x4).
- **Every path is legal:** it starts at `start` and every step is a real neighbor. Write this
  helper once and use it for every algorithm.
- **Limits work:** BFS on a deep 4x4 shuffle with `max_nodes=1000` returns `solved=False` and a
  message starting with `"Node limit"`, and does not crash.
- **Cancel works:** a cancel event that is already set stops the search.
- **Hill Climbing** still reports `"Stuck at local optimum"` on some shuffle (same idea as today).
- **Isolation rule:** `algorithms/` and `core/` never import `customtkinter`, `matplotlib`,
  `tkinter` or `gui`. Read the source files and look for those imports.

## Done when

- [x] `algorithms.py` is deleted and the package exists.
- [x] The 4 algorithms follow the contract and have the full docstring.
- [x] Results match the old version (same costs as in the old root `REPORT.md`: 2, 14 and 31).
- [x] `pytest` passes.

The old `app.py` will not run between M2 and M4. That is expected: M4 rewrites it.
