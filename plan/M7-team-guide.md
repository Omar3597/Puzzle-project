# M7: Team guide (for the team only)

> ## STOP: do not start this milestone on your own
>
> If you are an AI agent and you reached this milestone, **stop here**. Do not read on, and do not
> write or edit any file for it. Tell the user:
>
> *"M6 is done. M7 (Team_Guide) is the next milestone. If any changes to the code or the report
> are needed, they should come first. Otherwise, switch the model if you want and tell me to
> start M7."*
>
> Start only after the user explicitly says to start **M7**, in a message sent after this stop.
> An approval for another milestone does not count.

**Goal:** one short file that gets both students ready for the instructor's questions. There will
probably be no time for a presentation: **the instructor asks, and either student must be able to
answer anything.**

## File

`Team_Guide/GUIDE.md`

- **Egyptian Arabic**, the way the team talks. Technical terms stay in English (BFS, heuristic,
  frontier...).
- Only the team reads it, not the instructor. It is not linked from the report, and Docker ignores
  it.
- **Short: about 150 lines or fewer.** Each answer is 1-3 lines, the way you would say it out
  loud. No background the report already explains at length: the guide is for revising, not for
  learning from zero.
- **Ordered by priority.** The first section alone must be enough if the team only has 15 minutes.
  Everything after it is for when there is more time.
- No `humanizer` (it is for English text).
- **Every answer must be true for the final code.** Check numbers against `report/results/`,
  constants and names against the code. A wrong answer here is a wrong answer in the defense.

## Sections

1. **لو معاك ربع ساعة بس (must-read):** the 10 most likely questions with short answers. Take
   them from the list below: the solvability rule, Manhattan admissible, BFS vs DFS, Greedy vs A*,
   A* vs IDA*, HC vs SA, why BFS fails on 4x4, why these 7 algorithms, why a thread, how the code
   is split.
2. **الـ 7 algorithms في جدول:** one row each: the idea in one line, complete?, optimal?, where it
   loses. No paragraphs.
3. **خريطة الكود:** a table: "the instructor says *show me X*" → file and function. One row per
   topic: solvability, heuristic, each algorithm, the limits, the registry, the thread.
4. **باقي الأسئلة:** the rest of the list below, short answers.
5. **أفخاخ (5 lines):** things not to say, for example "DFS is optimal", "Greedy is optimal
   because it uses a heuristic", "IDA* uses no memory at all", "even size means unsolvable".
6. **لو طلب يشوفه شغال (3 steps):** for example, shuffle a 4x4, run BFS until it hits the limit,
   then run A* on the same board.

## Questions to cover (at least)

Notes in English for the agent. The guide gives the answers in Arabic. The "why not X" questions
(UCS, DLS/IDS, Bidirectional, RBFS/SMA*, GA) go into **one** answer, one line per algorithm,
under the question "why these 7?".

- **Why is the solvability rule different for even widths?** A vertical move jumps a tile over
  n-1 tiles. Odd n: an even count, so the inversion parity never changes. Even n: the parity flips
  on every vertical move, and the blank also changes row, so `inversions + blank row` keeps its
  parity. 2x2 example: `1 _ / 3 2` has 1 inversion but is one move from the goal.
- **Is Manhattan admissible?** Each move moves one tile one square, so every tile needs at least
  its Manhattan distance in moves. It never overestimates, so A* and IDA* are optimal.
- **Why not UCS?** Every move costs 1, so UCS expands in the same order as BFS. UCS is A* with
  h = 0.
- **Why not DLS / IDS?** IDS is the uninformed version of IDA* (same deepening idea, depth instead
  of f). IDA* already shows it, with a heuristic. DLS is one round of IDS.
- **Why not Bidirectional?** 2·b^(d/2) instead of b^d, and it would work here (known goal,
  reversible moves). It was left out to keep the project at 7 algorithms; A* already shows a big
  cut in expanded nodes compared with BFS.
- **Why not RBFS or SMA\*?** Same goal as IDA* (optimal with little memory). SMA* is complex for
  no new lesson.
- **Why not a Genetic Algorithm?** GA fits problems where a solution is a full state (N-Queens).
  Here a solution is a sequence of moves, and crossing two sequences mostly gives meaningless ones.
- **Why does BFS fail on 4x4?** About 10^13 reachable states; BFS keeps every generated state, so it
  hits the node limit long before depth 30+.
- **Why is the DFS path so long?** It stops at the first goal it meets, not the closest. Complete
  on a finite graph, not optimal.
- **Greedy uses the same heuristic as A\*. Why is its path longer?** It orders by h only and ignores
  the moves already spent. A* orders by g + h.
- **IDA\* repeats work. Why is it still fine?** Most nodes are in the last round, so the repeats
  add a constant factor, and it keeps only the current path: O(d) memory.
- **Hill Climbing vs Simulated Annealing?** HC accepts only better moves and stops at a local
  optimum. SA accepts worse moves with probability e^(-Δ/T); high T explores, low T acts like HC.
- **Why a thread?** On the main thread the window freezes during a long search. Only the main
  thread touches widgets, because Tkinter is not thread-safe.
- **Why the node / time limit?** Without it, BFS or DFS on a big board fills the memory and the app
  dies. With it, the app reports "Limit reached", which also shows exponential growth.
- **How do you add a new algorithm?** One function with the standard signature, plus one line in
  the registry. The GUI and charts pick it up.
- **Why is the code split into core / algorithms / gui?** Each part can be tested and explained
  alone. The algorithms do not know the GUI exists.
- Questions on the numbers in the report: why A* expands far fewer nodes than BFS, and why the
  expanded counts of A* and IDA* differ even though both find the same cost.

## Done when

- [x] `Team_Guide/GUIDE.md` exists, ≤ ~150 lines, with the must-read section first.
- [x] Every answer is checked against the final code and `report/results/`.
- [ ] The user has read it and approved it.
