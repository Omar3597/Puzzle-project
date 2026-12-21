# N-Puzzle AI Solver

## 1. Problem and agent

The N-puzzle is an N x N board with N² − 1 numbered tiles and one empty square, the blank. A move slides a tile next to the blank into it, which is the same as moving the blank Up, Down, Left or Right. The goal is the tiles in order, read row by row, with the blank in the bottom-right corner. For N = 3:

```
1 2 3
4 5 6
7 8 _
```

The program lets the user choose the board size (N = 2 to 6) and the number of random shuffle moves. It then runs one of seven search algorithms, animates the search and the solution, and compares the algorithms in charts of time, expanded nodes and path length.

The agent is a goal-based, problem-solving agent. It searches its model of the puzzle for a sequence of moves that reaches the goal, and only then carries the moves out. The environment is fully observable, deterministic, static, discrete, sequential and single-agent, so a plan made in advance always works.

| PEAS | Description |
|---|---|
| Performance measure | reach the goal; a short path (few moves); few expanded nodes; little time |
| Environment | the N x N board with N² − 1 tiles and the blank |
| Actuators | move the blank Up, Down, Left or Right |
| Sensors | the position of every tile (the current state) |

## 2. Problem formulation and methodology

- **States:** a tuple of N² numbers read row by row, with `0` for the blank, for example `(1, 2, 3, 4, 0, 6, 7, 5, 8)`.
- **Initial state:** the goal after the number of random moves the user chose (1 to 200). A shuffle never undoes its previous move, and it starts from the goal, so the start state is always solvable.
- **Actions:** move the blank Up, Down, Left or Right, if it stays on the board: 2 moves in a corner, 3 on an edge, 4 inside.
- **Transition model:** the blank swaps places with the tile it moves onto.
- **Goal test:** the state equals the goal `(1, 2, ..., N² − 1, 0)`.
- **Path cost:** every move costs 1, so the cost of a path is its number of moves.

**Reachable states.** The tiles can be placed in (N²)! ways, and exactly half of them can reach the goal: (N²)!/2. That is 181,440 states for 3x3, about 1.05 × 10¹³ for 4x4 and about 7.8 × 10²⁴ for 5x5.

**Solvability.** An inversion is a pair of tiles (the blank is ignored) that appear in the wrong order when the board is read row by row. A horizontal move never changes this order. A vertical move takes one tile past the N − 1 tiles between its old and new square, so it changes the number of inversions by an amount with the same parity as N − 1.

- **Odd N** (3x3, 5x5): N − 1 is even, so the parity of the inversion count never changes. The goal has 0 inversions, so a state is solvable exactly when its inversion count is even.
- **Even N** (2x2, 4x4, 6x6): N − 1 is odd, so every vertical move flips the parity of the inversion count and also moves the blank one row. The sum (inversions + blank row) therefore keeps its parity. With rows counted from 0 at the top, the goal's sum is 0 + (N − 1), which is odd, so a state is solvable exactly when its sum is odd.

The 2x2 board shows why the odd-N rule alone is not enough:

| State (row by row) | Inversions | Blank row | Sum | Solvable? |
|---|---|---|---|---|
| `(1, 0, 3, 2)` | 1 (3 before 2) | 0 | 1, odd | yes: moving the blank Down reaches the goal |
| `(0, 1, 2, 3)` | 0 | 0 | 0, even | no, although it has no inversions |

**Heuristic.** The informed algorithms use the Manhattan distance: for every tile (not the blank), the number of rows plus the number of columns between its square and its goal square, summed over all tiles. Each move shifts exactly one tile by one square, so the distance falls by at most 1 per move and can never be larger than the number of moves still needed: it is admissible, and by the same argument consistent.

## 3. Algorithms

In this section b is the branching factor (at most 4 here), d is the depth of the shallowest solution and m is the maximum depth of the search.

### Uninformed search

**BFS** (Breadth-First Search) expands the shallowest node first, using a FIFO queue. It records every generated state in a `parents` table, which is also used to rebuild the path, so it never adds a state twice. Every move costs 1, so the first time BFS takes the goal from the queue, it has a shortest path.

**DFS** (Depth-First Search) expands the deepest node first, using a LIFO stack. Its code mirrors BFS: a list used as a stack, `pop()` in place of `popleft()`, and the neighbors pushed in reverse so the first one is expanded first. It keeps the same visited table, so it is complete on the finite puzzle graph, but it follows one branch as far as it goes and returns whatever path it finds first.

### Informed search

**Greedy Best-First (Manhattan)** always expands the node with the smallest Manhattan distance h. It ignores how many moves it took to reach that node, so it is fast but usually returns a longer path than needed.

**A\* (Manhattan)** expands the node with the smallest f = g + h, where g is the number of moves made so far. Because h is admissible, A\* returns an optimal path. When it finds a shorter way to a state it has already seen, it records the new cost and skips the old queue entry.

### Memory-bounded search

**IDA\* (Manhattan)** runs depth-first search with a limit on f. A branch stops as soon as its f is larger than the limit; if the goal was not found, the next round uses the smallest f that was cut off as the new limit. It finds the same optimal cost as A\* but keeps only the current path in memory, at the price of expanding nodes again in every round.

### Local search

**Hill Climbing** (steepest ascent) looks at all neighbors, moves to the one with the smallest Manhattan distance, and stops when no neighbor is strictly better. It uses almost no memory, but it stops at local optima, which the program reports as "Stuck at local optimum".

**Simulated Annealing** picks a random neighbor at each step. A neighbor that is not worse is always taken; one that is worse by Δ is taken with probability exp(−Δ / T). Each move changes the Manhattan distance by exactly 1, so at the starting temperature T = 1 a worse move is taken 37% of the time. T is multiplied by 0.99997 after every step, so the search starts close to a random walk and ends close to Hill Climbing. It stops at the goal or after 50,000 steps, when T has fallen to about 0.22.

**Summary of the seven algorithms**

| Algorithm | Complete? | Optimal? | Time | Space |
|---|---|---|---|---|
| BFS | yes | yes (every move costs 1) | O(b^d) | O(b^d) |
| DFS | yes, on a finite graph with a visited table | no | O(b^m) | stack O(bm), but the visited table can hold every reachable state |
| Greedy Best-First (Manhattan) | yes, on a finite graph with a visited table | no | O(b^m) worst case | O(b^m) worst case |
| A\* (Manhattan) | yes | yes (admissible h) | O(b^d) worst case | O(b^d), keeps every generated node |
| IDA\* (Manhattan) | yes | yes (admissible h) | O(b^d) worst case, with repeated work | O(bd) |
| Hill Climbing | no | no | O(b) per step | O(1) |
| Simulated Annealing | no | no | O(b) per step, at most 50,000 steps | O(1) |

## 4. Implementation

The program is written in Python with the standard library, customtkinter for the window, matplotlib for the charts and pytest for the tests. It has three packages, and the dependencies go one way only:

```
gui  ──►  algorithms  ──►  core
```

| Package | Contents |
|---|---|
| `core/` | the problem, `Puzzle(n)`: goal, neighbors, Manhattan distance, solvability, shuffle. It imports nothing from the project. |
| `algorithms/` | one file per category (`uninformed.py`, `informed.py`, `memory_bounded.py`, `local_search.py`) and `base.py` with the shared machinery. It never imports GUI code; a test checks this. |
| `gui/` | the window, the board, the controls, the charts and the worker thread. |

**One contract for all seven algorithms.** Every algorithm has the form `algorithm(puzzle, start, stats)`, returns the path and a message, and calls `stats.expand(state)` once for each expanded node. Counting, timing, the limits and the states kept for the animation all live in `base.py`, so each algorithm function holds only its search logic. The GUI, the tests and the benchmark run every algorithm through `run_algorithm(...)`, which returns a `SearchResult`.

**Limits.** A search stops after `MAX_NODES` = 300,000 expanded nodes or `MAX_SECONDS` = 15 seconds, and reports "Node limit reached (300,000)" or "Time limit reached (15 s)". The node limit is above the 181,440 reachable 3x3 states, so BFS can still solve any 3x3 board.

**Background thread.** The search runs in a worker thread, so the window never freezes and the Cancel button works. Tkinter is not thread-safe, so only the main thread touches the widgets: the worker puts its result on a `queue.Queue`, and the main thread checks the queue every 50 ms with `after()`. Cancel sets a `threading.Event`, which `stats.expand` checks at every node. With Python's default thread switch interval of 5 ms the window redrew slowly during a search, so the program sets it to 0.5 ms.

**Animation.** After a run, the board quickly replays the first 200 expanded states, then plays the solution one move at a time. Paths longer than 100 moves (DFS, Simulated Annealing) skip the move-by-move part and show only the final board.

![Figure 1. A 3x3 board solved by A* (green), with the move list, and the charts after running all seven algorithms on this board.](screenshots/01-solved.png)

## 5. Results

These numbers come from `python scripts/benchmark.py`, which runs every algorithm through `run_algorithm` without the GUI. Its seed is fixed, so the boards, paths and node counts never change. The time covers the algorithm only, is the best of 3 runs when the board was solved, and depends on the computer. The 4x4 board is the goal after 25 random moves, the 5x5 board after 40.

<!-- results: boards -->
| Board | Start state (row by row, 0 = blank) |
|---|---|
| 3x3 hard | `8 6 7 2 5 4 3 0 1` |
| 4x4 | `2 3 4 8 6 7 10 11 1 5 15 14 13 9 0 12` |
| 5x5 | `1 9 8 3 5 7 4 10 14 15 12 2 17 13 19 6 16 22 18 20 11 21 0 23 24` |
<!-- end results -->

On the hard 3x3 board, BFS, A\* (Manhattan) and IDA\* (Manhattan) all find the optimal cost of 31 moves. BFS expanded 181,439 nodes, every reachable 3x3 state but one; A\* (Manhattan) expanded about 9 times fewer. IDA\* (Manhattan) expanded fewer nodes than A\* (Manhattan), although it repeats work in every round: most of the nodes A\* expanded had f = 31, the final cost, while the last round of IDA\* reached the goal early among those nodes.

**All seven algorithms on the hard 3x3 board**

<!-- results: table_3x3.md -->
| Algorithm | Category | Result | Path length | Expanded nodes | Time (s) |
|---|---|---|---|---|---|
| BFS | Uninformed | Solved | 31 | 181,439 | 0.2975 |
| DFS | Uninformed | Solved | 40,757 | 44,186 | 0.0829 |
| Greedy Best-First (Manhattan) | Informed | Solved | 47 | 100 | 0.0004 |
| A* (Manhattan) | Informed | Solved | 31 | 20,291 | 0.0825 |
| IDA* (Manhattan) | Memory-bounded | Solved | 31 | 14,196 | 0.0488 |
| Hill Climbing | Local search | Stuck at local optimum | - | 2 | 0.0000 |
| Simulated Annealing | Local search | Solved | 1,805 | 3,303 | 0.0113 |
<!-- end results -->

![Figure 2. Expanded nodes on the hard 3x3 board (log scale). The bars use the short names from the program's charts: Greedy, HC = Hill Climbing, SA = Simulated Annealing.](results/nodes_3x3_hard.png)

**The same algorithms on three board sizes** (path length, or the reason the run failed)

<!-- results: table_sizes.md -->
| Algorithm | 3x3 hard | 4x4 | 5x5 |
|---|---|---|---|
| BFS | 31 | limit | limit |
| DFS | 40,757 | limit | limit |
| Greedy Best-First (Manhattan) | 47 | 47 | 40 |
| A* (Manhattan) | 31 | 25 | 36 |
| IDA* (Manhattan) | 31 | 25 | 36 |
| Hill Climbing | stuck | stuck | stuck |
| Simulated Annealing | 1,805 | 6,629 | no goal |
<!-- end results -->

Here "limit" means the 300,000-node limit was reached, "stuck" means Hill Climbing stopped at a local optimum, and "no goal" means Simulated Annealing used all its 50,000 steps without reaching the goal.

![Figure 3. BFS on a 4x4 board shuffled with 30 moves stops at the node limit (red board). The charts show all seven runs on this board; grey hatched bars are runs that did not reach the goal.](screenshots/02-limit-reached.png)

## 6. Discussion and conclusion

| Pair | What the runs show |
|---|---|
| BFS vs DFS | The two functions look almost the same, but BFS returns the optimal 31 moves on the hard 3x3 board and DFS a path of 40,757 moves. Both reach the node limit on the 4x4 and 5x5 boards. |
| Greedy vs A\* | Same heuristic. Ignoring g lets Greedy Best-First expand 100 nodes instead of 20,291 on the hard 3x3 board, but its path is 47 moves instead of 31. |
| A\* vs IDA\* | The same optimal costs on all three boards (31, 25 and 36). A\* keeps every generated state in memory; IDA\* keeps only the current path and pays with repeated work. |
| Hill Climbing vs Simulated Annealing | Hill Climbing is stuck on all three boards. Simulated Annealing escapes the local optima on the 3x3 and 4x4 boards, with long walks of 1,805 and 6,629 moves, but not on the 5x5 board within 50,000 steps. |

**Exponential growth.** BFS solved the hard 3x3 board (31 moves) but stopped at the 300,000-node limit on the 4x4 board, which needs only 25. The 3x3 puzzle has 181,440 reachable states in all and the 4x4 puzzle about 10¹³, and the number of states within d moves of the start grows exponentially with d. A\* (Manhattan) solved the same 4x4 board with 992 expanded nodes and the 5x5 board with 1,914: with a good heuristic, the difficulty depends mainly on how far the start is from the goal, not only on N.

**Conclusion: which algorithm to use.**

- An optimal path: A\* (Manhattan) is the simplest; IDA\* (Manhattan) gives the same path with very little memory.
- Any path, fast, on a large board: Greedy Best-First (Manhattan).
- BFS: small boards only, as an optimal baseline that needs no heuristic.
- DFS and Hill Climbing: not useful for this puzzle, kept to show their weaknesses. Simulated Annealing does better than Hill Climbing but returns very long paths.
