# N-Puzzle AI Solver: Upgrade Plan

The current project solves the 8-puzzle (3x3) with 4 algorithms. This plan turns it into an
**N x N puzzle solver (N = 2..6)** with **7 algorithms**, and reorganizes the code so every part
can be explained on its own in the defense.

## Decisions already taken

| Topic | Decision | Why |
|---|---|---|
| Board size | User picks N from **2 to 6** (default 3) | Above 6 nothing new can be shown and the tiles get too small. 2x2 is the smallest board that shows the even-width solvability rule. |
| Difficulty | User picks the **number of shuffle moves** | Difficulty depends on how far the start is from the goal, not on N alone. |
| Custom state input | **Removed** | Typing 25 or 36 numbers by hand is useless. Shuffle always gives a solvable start. |
| Safety limit | Every algorithm stops at **300,000 expanded nodes or 15 seconds** and reports `Limit reached` | Keeps the app alive on big boards, and shows exponential growth live. 300,000 is above 181,440 (all solvable 3x3 states), so any 3x3 can still be solved by BFS. |
| Running | Algorithms run in a **background thread**, with a Cancel button | The window must never freeze. |

## Algorithms

| Category | Algorithm | Status |
|---|---|---|
| Uninformed | BFS | exists, to be moved |
| Uninformed | DFS | **new** |
| Informed | Greedy Best-First | **new** |
| Informed | A* (Manhattan) | exists, to be moved |
| Memory-bounded | IDA* (Manhattan) | exists, to be moved |
| Local search | Hill Climbing | exists, to be moved |
| Local search | Simulated Annealing | **new** |

Seven algorithms, in pairs that each teach one comparison:

- BFS vs DFS: breadth first vs depth first.
- Greedy vs A*: same heuristic, with or without the cost so far.
- A* vs IDA*: the same optimal search with a lot of memory or very little.
- Hill Climbing vs Simulated Annealing: getting stuck vs escaping a local optimum.

Not implemented (see the reasons in [M5](M5-report-and-defense.md#questions-to-be-ready-for)):
UCS, DLS, IDS, Bidirectional, RBFS, SMA*, Genetic Algorithm.

## Target structure

```
Puzzle-project/
├── main.py                    # entry point: python main.py
├── core/
│   └── puzzle.py              # the problem: Puzzle(n), states, moves, heuristic, solvability, shuffle
├── algorithms/
│   ├── __init__.py            # ALGORITHMS registry (name, short label, category, function)
│   ├── base.py                # SearchStats, LimitReached, SearchResult, run_algorithm, build_path
│   ├── uninformed.py          # bfs, dfs
│   ├── informed.py            # greedy, astar
│   ├── memory_bounded.py      # idastar
│   └── local_search.py        # hill_climbing, simulated_annealing
├── gui/
│   ├── theme.py               # colors, sizes, animation delays
│   ├── sidebar.py             # controls: size, shuffle moves, algorithm, run/cancel, status
│   ├── board_view.py          # draws an N x N board
│   ├── charts_view.py         # comparison charts
│   └── app.py                 # main window: connects the parts, runs the worker thread
├── tests/
│   ├── test_puzzle.py
│   └── test_algorithms.py
├── scripts/
│   └── benchmark.py           # produces the results table for REPORT.md
├── plan/                      # this folder
├── Team_Guide/                # guides for the team (content to be decided)
├── AGENT.md                   # context and rules for anyone (human or AI) working on the code
├── REPORT.md
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

The algorithm files follow the same 4 categories as the lecture, so each file can be presented by
one person.

### Dependency rule (the most important one)

```
gui  ──►  algorithms  ──►  core
```

- `core` imports nothing from the project.
- `algorithms` imports only `core`. **No GUI code, no `customtkinter`, no `matplotlib`.**
- `gui` imports both, and is the only place that knows about windows, colors or threads.

A test checks this rule (see [M2](M2-algorithm-framework.md)).

## Code style (so the code is easy to explain)

1. **One algorithm = one function.** Its docstring gives the idea in 2-3 lines plus:
   complete? optimal? time? space?
2. **Algorithms contain only search logic.** Counting nodes, timing, limits and the explored list
   for the animation all live in `base.py`, so every algorithm is short and does one thing.
3. Full-word names: `frontier`, `visited`, `parents`, `limit`, not `q`, `v`, `p`, `l`.
4. Comments explain **why**, not what.
5. A state stays a **tuple of N*N ints**, read row by row, `0` = blank. Tuples are hashable, so
   they can go into sets and dict keys.
6. No magic numbers: limits and delays are named constants.

## Milestones

Do them in order. Each one ends with the tests passing and the app still runnable.

| # | Milestone | Priority |
|---|---|---|
| [M1](M1-core-puzzle.md) | Core: generalize the puzzle to N x N, fix solvability | MUST |
| [M2](M2-algorithm-framework.md) | Algorithm framework + move the 4 existing algorithms | MUST |
| [M3](M3-new-algorithms.md) | The 3 new algorithms | MUST |
| [M4](M4-gui.md) | GUI split into components, N x N board, worker thread | MUST |
| [M5](M5-report-and-defense.md) | Benchmark, REPORT.md, Docker, defense notes | MUST (benchmark is NICE) |

Progress:

- [ ] M1 Core puzzle
- [ ] M2 Algorithm framework
- [ ] M3 New algorithms
- [ ] M4 GUI
- [ ] M5 Report and defense
