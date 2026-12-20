# M3: The 3 new algorithms

**Goal:** add DFS, Greedy Best-First and Simulated Annealing. Each one follows the contract from
M2:

```python
def name(puzzle, start, stats) -> (path, message)
```

Each one calls `stats.expand(state)` on every expansion, gets a full docstring
(idea / complete / optimal / time / space), and one line in the `ALGORITHMS` registry.

Order: Greedy (almost a copy of A*), then DFS, then Simulated Annealing.

---

## 1. Greedy Best-First: `informed.py`

- A priority queue ordered by **h only** (Manhattan), not g + h.
- Graph search: a `visited` set, so it never expands the same state twice.
- Keep the `counter` tie-breaker from A*, so the heap never has to compare two states.
- **Defense point:** same heuristic as A*, but it ignores the cost so far. It is much faster and
  works on 5x5 and 6x6, but the path is usually longer than optimal. Put A* and Greedy side by
  side in the chart.

## 2. DFS: `uninformed.py`

- **Iterative**, with a list used as a stack. A recursive DFS would pass Python's recursion
  limit (1000).
- Graph search with a `parents` dict as the visited set, as in BFS. Without it, DFS loops forever
  between two states.
- Push the neighbors in reverse order, so the first neighbor is expanded first (easier to explain).
- BFS and DFS differ by one line, `popleft()` against `pop()`. Write them so the two functions look
  alike, and show them next to each other in the defense.
- **Expected behavior:** on 3x3 it finds a solution, but with a path of **thousands of moves**.
  On 4x4 and up it reaches the limit. That is the lesson: complete on a finite graph, far from
  optimal.

## 3. Simulated Annealing: `local_search.py`

```python
def simulated_annealing(puzzle, start, stats, rng=random,
                        start_temperature=..., cooling=..., max_steps=...):
    """Like Hill Climbing, but sometimes accepts a worse move, with probability
    e^(-delta / T). T starts high (explore) and cools down (exploit)."""
```

- Energy = `puzzle.manhattan(state)`. The goal has energy 0.
- Every step: pick a **random** neighbor. If it is better, take it. If it is worse by `delta`,
  take it with probability `exp(-delta / T)`. Then `T = T * cooling`.
- Stop when the goal is reached, or T is close to 0, or after `max_steps`. The message is
  `"Solved"` or `"Did not reach the goal (T cooled down)"`.
- Start with T0 = 10, cooling 0.999 and max steps 50,000, then tune them on 3x3 shuffles (done: T0 = 1, cooling 0.99997 solves 100 of 100, the first values only 25 of 100; see the comment in `local_search.py`). Write
  the final values as named constants, with a comment on how they were chosen.
- The returned path is the real walk (it can be long, and it wanders). The GUI handles long paths
  (M4).
- `rng` is a parameter so the tests are repeatable.
- **Defense point:** this fixes the weakness that the old report admits for Hill Climbing
  ("random restarts, simulated annealing ... are outside this project").
  Run both on the same shuffle: HC gets stuck, SA gets out of the local optimum.

---

## Final registry order

```python
ALGORITHMS = [
    # Uninformed
    AlgorithmInfo("BFS", "BFS", "Uninformed", bfs),
    AlgorithmInfo("DFS", "DFS", "Uninformed", dfs),
    # Informed
    AlgorithmInfo("Greedy Best-First (Manhattan)", "Greedy", "Informed", greedy),
    AlgorithmInfo("A* (Manhattan)", "A*", "Informed", astar),
    # Memory-bounded
    AlgorithmInfo("IDA* (Manhattan)", "IDA*", "Memory-bounded", idastar),
    # Local search
    AlgorithmInfo("Hill Climbing", "HC", "Local search", hill_climbing),
    AlgorithmInfo("Simulated Annealing", "SA", "Local search", simulated_annealing),
]
```

## Tests to add

- Greedy and DFS: the path is legal and ends at the goal, and its length is **>=** the optimal
  cost (from A*).
- DFS on a 4x4 deep shuffle with a small `max_nodes`: returns `Node limit reached`, no crash.
- Simulated Annealing with a fixed seed solves an easy 3x3, and its path is legal.
- Simulated Annealing on a board where Hill Climbing gets stuck: with a fixed seed it reaches the
  goal.
- Every new algorithm: a cancel event that is already set stops it (the generic helper from M2).

## Done when

- [x] 7 algorithms are in the registry.
- [x] `pytest` passes.
- [x] Each new function has the full docstring.
