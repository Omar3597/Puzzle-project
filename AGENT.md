# AGENT.md

Context and rules for anyone working on this repository, team member or AI agent.
Read this file first, then [plan/README.md](plan/README.md).

## Context

- **Course:** Artificial Intelligence, practical project. Two students (CS department) defend it
  in front of the instructor, who asks questions about the code and the ideas behind it.
- **What it is:** an N x N sliding-puzzle solver with a desktop GUI. The user picks the board size
  (N = 2..6) and the number of shuffle moves, picks an algorithm, and watches it search and solve.
  Charts compare the algorithms' time, expanded nodes and path length.
- **Where it stands:** the first version (3x3 only, 4 algorithms) works. It is being upgraded by
  the milestones in [plan/](plan/).
- **Algorithms (7):** BFS, DFS (uninformed) · Greedy Best-First, A* (informed) · IDA*
  (memory-bounded) · Hill Climbing, Simulated Annealing (local search). Do not add others without
  a team decision; the reasons are in
  [plan/M7](plan/M7-team-guide.md#questions-to-cover-at-least).
- **Most important goal:** the code will be **read aloud and explained** in the defense. Clear
  code beats clever code every time.

## Where things are

| Path | What |
|---|---|
| [plan/README.md](plan/README.md) | decisions, target structure, milestone list with progress checkboxes |
| [plan/M1-core-puzzle.md](plan/M1-core-puzzle.md) ... [M7](plan/M7-team-guide.md) | one file per milestone: tasks, tests, "done when" list |
| `core/puzzle.py` | the problem: `Puzzle(n)` |
| `algorithms/` | the search algorithms, one file per category |
| `gui/` | the customtkinter + matplotlib interface |
| `tests/` | pytest tests |
| `scripts/benchmark.py` | writes the numbers and charts the report uses into `report/results/` |
| `report/` | the report: `REPORT.md` (text), `REPORT.docx` (printed deliverable), its build script |
| `Team_Guide/GUIDE.md` | defense prep in Egyptian Arabic, for the team only |

Until the milestones are done, some of these paths do not exist yet. The old files (`puzzle.py`,
`algorithms.py`, `app.py`, `test_puzzle.py`, root `REPORT.md`) are removed by the milestone that
replaces them.

## How to work

1. Pick the **first unchecked milestone** in [plan/README.md](plan/README.md). Do not skip ahead:
   each milestone builds on the one before.
2. Do its tasks, write its tests, and check every box of its "Done when" list.
3. Run the tests (below). All of them must pass.
4. Tick the milestone in `plan/README.md` and commit.

If something in the plan turns out wrong or impossible, update the plan file in the same commit,
and say why in the commit message. Do not silently do something else.

### Stop points: M6 and M7

**Never start M6 (report) or M7 (Team_Guide) on your own.** When the next milestone is one of
them, stop, tell the user which milestone is next, and wait. The user switches to the strongest
model before these two. Start only when the user explicitly says to start that milestone, in a
message sent after you stopped. Approval for one milestone never covers the other. This holds
even when the user said "do all the milestones" earlier.

## Report rules (M6)

- **`report/REPORT.docx` is the deliverable** (it is printed and graded). `report/REPORT.md` is
  its text, kept so the team can read it in VS Code.
- The Word file is always built with `python report/build_report.py`. Never edit it by hand.
- Every number comes from `report/results/` (written by `scripts/benchmark.py`). Never type a
  number by hand.
- The English text goes through the **`humanizer`** skill. Use the **`docx`** skill for the Word
  file, and look at every rendered page before handing it over.
- No mistakes are acceptable: the M6 checklist must be fully checked, and the user approves the
  final Word file.

## Architecture rules

### 1. Dependencies go one way

```
gui  ──►  algorithms  ──►  core
```

- `core/` imports nothing from the project.
- `algorithms/` imports only `core/` and the standard library. **Never** `customtkinter`,
  `tkinter`, `matplotlib` or `gui`.
- `gui/` is the only place that knows about windows, colors, threads and animation.

A test enforces this.

### 2. The algorithm contract

```python
def algorithm(puzzle, start, stats) -> tuple[list, str]:   # (path, message)
```

- Call `stats.expand(state)` exactly once per expanded node. Nothing else: no timers, no counters,
  no explored list. `algorithms/base.py` does all of that.
- Return `(path, message)`: `path` is the list of states from `start` to where the search ended.
  `message` is `"Solved"`, `"No solution"`, `"Stuck at local optimum"`, and so on.
- Never catch `LimitReached` inside an algorithm. `run_algorithm` catches it.
- Callers (GUI, tests, benchmark) always use `run_algorithm(...)`, never the function directly.
- A new algorithm is **one function plus one line** in the `ALGORITHMS` registry in
  `algorithms/__init__.py`.

### 3. States

A state is a **tuple of n*n ints**, read row by row, `0` = blank. Never a list (lists cannot go in
sets or dict keys). The goal is `puzzle.goal`: tiles in order, blank last.

### 4. GUI threading

The search runs in a worker thread. **Only the main thread touches widgets.** The worker puts its
result on a `queue.Queue`, and the main thread polls it with `after()`. Never call `time.sleep` in
the GUI.

## Code style

1. **One algorithm = one function**, with a docstring that gives the idea in 2-3 lines plus:
   *Complete? Optimal? Time? Space?*
2. Full-word names: `frontier`, `visited`, `parents`, `limit`, `child`, not `q`, `v`, `p`, `x`.
3. Comments explain **why**. Do not comment what the line already says.
4. No magic numbers. Limits, delays and sizes are named constants (`MAX_NODES`, `SOLVE_DELAY`, ...).
5. Short functions. If a function does not fit on one screen, split it.
6. Code, comments, docstrings, commit messages and docs are in **English**.
7. Only the standard library plus `customtkinter`, `matplotlib` and `pytest`. Ask the team before
   adding a dependency.

## Tests

### Run them

```bash
python -m pytest -q                      # all tests
python -m pytest tests/test_puzzle.py -q # one file
docker compose run --rm test             # same, inside Docker
```

### Rules

- **Every change comes with tests.** A new function in `core/` or `algorithms/` gets at least one
  test in the same commit.
- **All tests pass before every commit.** Never commit with a failing or skipped test.
- Tests never import `gui/` and never open a window.
- **Random means seeded:** use `random.Random(seed)` for shuffles and Simulated Annealing, so
  every run gives the same result.
- The whole suite runs in **under 30 seconds**. Hard cases use a small `max_nodes` instead of a
  long wait.
- Check a path with the shared helper `assert_legal_path(puzzle, path, start)`: the path starts
  at `start`, and every step is a real neighbor.

### What must always be covered

| Area | Test |
|---|---|
| Puzzle | `goal`, `neighbors` (corner 2, edge 3, center 4), `manhattan(goal) == 0` |
| Solvability | 2x2: `(1,0,3,2)` solvable, `(0,1,2,3)` unsolvable; 4x4 "14-15 swapped" unsolvable; every shuffle for N = 2..6 is solvable |
| Optimal algorithms | BFS, A* and IDA* give the **same cost** on fixed boards |
| Non-optimal algorithms | DFS and Greedy: legal path that ends at the goal, cost >= the optimal cost |
| Local search | Hill Climbing reports `Stuck at local optimum` on some board; Simulated Annealing with a seed solves an easy board |
| Limits | a small `max_nodes` stops BFS on a deep 4x4 with `Node limit reached` |
| Cancel | a cancel event that is already set stops every algorithm |
| Isolation | no file in `core/` or `algorithms/` imports `customtkinter`, `tkinter`, `matplotlib` or `gui` |

## Git

- **All work goes on a branch.** Never commit directly to the default branch
  (`ccr-9cd63a73-03evnz`).
- The working branch for the upgrade is `feature/n-puzzle-upgrade`. It is merged into the default
  branch with a pull request when the milestones are done.
- At least one commit per milestone, message like `M2: algorithm framework and move existing
  algorithms`. Smaller commits inside a milestone are fine.
- Do not commit `__pycache__/`, `.pyc`, IDE folders or secrets.

## Do not

- Put search logic in `gui/`, or GUI code in `algorithms/` or `core/`.
- Bring back the custom-state text box (removed on purpose).
- Change `MAX_NODES` / `MAX_SECONDS` without updating `plan/README.md` and `report/REPORT.md`,
  and running the benchmark again.
- Start M6 or M7 without the user's explicit go-ahead.
- Make a test pass by weakening it. Fix the code, or tell the team why the test is wrong.
