# M5: Benchmark, report, Docker and defense preparation

## 1. Benchmark script: `scripts/benchmark.py` (NICE, but makes the report credible)

- Fixed seed, so the numbers are the same on every run.
- Runs every algorithm through `run_algorithm` (no GUI) on:
  - 3x3: easy (10 moves), medium (20), hard (the known 31-move board `8,6,7,2,5,4,3,0,1`)
  - 4x4: easy (15 moves), medium (30)
  - 5x5: 40 moves (mostly to show who reaches the limit)
- Prints a Markdown table to paste into REPORT.md: puzzle, algorithm, solved / message, path
  length, expanded nodes, time.

## 2. REPORT.md updates

| Section | Change |
|---|---|
| 1. Problem | N x N, N = 2..6; goal = tiles in order, blank last |
| 4. Formulation | state space (n*n)!/2 reachable states; **solvability rule for odd and even widths** with the 2x2 example |
| 5. Algorithms | 7 algorithms grouped by the 4 categories; for each: idea, complete, optimal, time, space |
| New: Limits | why 300,000 nodes / 15 s, and what "Limit reached" means |
| New: Code structure | the dependency diagram `gui -> algorithms -> core` and the contract `(puzzle, start, stats) -> (path, message)` |
| 6. Results | the benchmark table |
| 7-9 | update the comparison by pairs: BFS vs DFS, Greedy vs A*, A* vs IDA*, HC vs SA |
| 10. Screenshots | add: 4x4 and 6x6 board, a "Limit reached" run, the 7-bar chart |

Also fix the old naming mix-up: the board called "Medium" in the report is the one called `HARD`
in the tests.

## 3. Docker

- `Dockerfile`: `COPY puzzle.py algorithms.py app.py test_puzzle.py ./` no longer matches.
  Use `COPY . .`, and add `plan/`, `Team_Guide/`, `scripts/` and `AGENT.md` to `.dockerignore`.
- `CMD ["python", "main.py"]`
- `docker-compose.yml`, `test` service: `command: python -m pytest -q`
- `requirements.txt`: add `pytest`.

## 4. Who explains what (suggestion)

| Part | Files |
|---|---|
| Problem formulation, solvability, heuristic | `core/puzzle.py` |
| Framework: limits, contract, registry, isolation | `algorithms/base.py`, `algorithms/__init__.py` |
| Uninformed search (BFS, DFS) | `algorithms/uninformed.py` |
| Informed + memory-bounded (Greedy, A*, IDA*) | `algorithms/informed.py`, `algorithms/memory_bounded.py` |
| Local search | `algorithms/local_search.py` |
| GUI and threading | `gui/` |

## Questions to be ready for

**Why is the solvability rule different for even widths?**
A vertical move jumps a tile over n-1 tiles. If n is odd, that is an even number, so the
inversion parity never changes. If n is even, every vertical move flips the parity and also
moves the blank one row, so `inversions + blank row` keeps its parity. Example on 2x2: `1 _ / 3 2`
has 1 inversion, but it is one move from the goal.

**Is Manhattan distance admissible?**
Yes. Each move moves one tile by one square, so every tile needs at least its Manhattan distance
in moves. It never overestimates, so A* and IDA* are optimal.

**Why not UCS?**
Every move costs 1, so UCS expands nodes in the same order as BFS and gives identical results.
UCS is A* with h = 0.

**Why not DLS / IDS?**
IDS is the uninformed version of IDA*: the same "deepen and repeat" idea, with depth instead of f
as the limit. IDA* already shows that idea, with a heuristic. DLS is one round of IDS.

**Why not Bidirectional search?**
Two BFS searches, one from the start and one from the goal, meeting in the middle: 2·b^(d/2) nodes
instead of b^d. It would work here, because the goal is known and every move can be undone. It was
left out to keep the project at 7 algorithms, and A* already shows a big cut in expanded nodes
compared with BFS.

**Why not RBFS or SMA\*?**
They solve the same problem as IDA* (optimal search with little memory). IDA* already shows that
idea. SMA* is complex to implement correctly for no new lesson.

**Why not a Genetic Algorithm?**
GA fits problems where a solution is a complete state, like N-Queens. Here a solution is a
sequence of moves. Crossing two move sequences mostly produces illegal or meaningless sequences,
so a GA would mostly be measuring luck.

**Why does BFS fail on 4x4?**
The 4x4 puzzle has about 10^13 reachable states. BFS keeps every generated state in memory, so it
reaches the node limit long before the goal at depth 30+.

**DFS found a solution: why is it so long?**
DFS goes deep first and stops at the first goal it meets, not the closest one. It is complete on a
finite graph, but not optimal.

**IDA\* repeats work. Why is it still fine?**
Every round searches the tree again with a bigger f-limit, but most nodes are in the last round,
so the repeated rounds add only a constant factor. In exchange it keeps only the current path:
O(d) memory instead of A*'s whole frontier.

**Greedy uses the same heuristic as A\*. Why is its path longer?**
Greedy orders by h only. It goes toward whatever looks closest now and ignores how many moves it
has already spent. A* orders by g + h, so a long path is penalized.

**Hill Climbing vs Simulated Annealing?**
HC only accepts better moves, so it stops at a local optimum. SA accepts worse moves with
probability e^(-Δ/T). When T is high it explores, as T cools it behaves like HC.

**Why a thread?**
The search can take seconds. On the main thread the window freezes. The worker computes, and only
the main thread updates widgets, because Tkinter is not thread-safe.

## Done when

- [ ] Benchmark table is in REPORT.md.
- [ ] `docker compose run --rm test` passes and `docker compose up app` starts the app.
- [ ] Screenshots are added.
- [ ] Every team member has read the questions above.
