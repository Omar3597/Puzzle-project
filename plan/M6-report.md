# M6: The report (Word + Markdown)

> ## STOP: do not start this milestone on your own
>
> If you are an AI agent and you reached this milestone, **stop here**. Do not read on, and do not
> write or edit any file for it. Tell the user:
>
> *"M1-M5 are done. M6 (the report) is the next milestone. You wanted the strongest model for it,
> so switch the model and tell me to start M6."*
>
> Start only after the user explicitly says to start **M6**, in a message sent after this stop.
> An approval for another milestone does not count.

**Goal:** a short, readable report with no mistakes. It carries most of the grade.
**The Word file is the deliverable** (it gets printed). The Markdown file is there so the team can
read the same text in VS Code without opening Word.

## Files

```
report/
├── REPORT.md              # the text, readable in VS Code
├── REPORT.docx            # the printed deliverable, built from REPORT.md
├── build_report.py        # REPORT.md -> REPORT.docx (cover page + body)
├── requirements.txt       # python-docx (kept apart from the app's requirements)
├── results/               # written by scripts/benchmark.py (M5): never edit by hand
└── screenshots/           # taken by the team (list below)
```

The old `REPORT.md` in the project root is deleted. Its content moves to `report/REPORT.md` and is
rewritten there.

**Why a build script:** the text lives in one place. Edit `REPORT.md`, run
`python report/build_report.py`, and the Word file matches it. Never edit `REPORT.docx` by hand,
because the next build overwrites it.

## Cover page (Word only, page 1)

A copy of the team's previous project cover, with the course, project title and students changed.
Everything is centered, in one sans-serif font (Aptos or Calibri):

| Line | Text | Style |
|---|---|---|
| 1 | October 6 University | bold, large |
| 2 | Faculty of Information Systems and Computer Science | bold, medium |
| 3 | AIM 315 - Intelligent Agent & Search Problem - Practical Project | regular, small |
| (space) | | |
| 4 | N-Puzzle AI Solver | bold, very large (the project title) |
| (space) | | |
| 5 | Team Members | bold, small |
| 6 | the table below | |
| (space) | | |
| 7 | Academic Year 2026/2027 | regular, small |

Team Members table, with thin black borders, header row in bold:

| No. | Name | Department | ID |
|---|---|---|---|
| 1 | عمر مصباح احمد متولي الجوهري | CS | 24003289 |
| 2 | عبدالرحمن صابر فتوح عطيه ديده | CS | 24003409 |

- Copy the names **character by character**. Arabic runs need right-to-left set (`w:rtl`) and an
  Arabic-capable complex-script font, or Word can show the letters in the wrong order.
- The body starts on page 2 (page break after the cover).
- Page numbers in the footer, starting from the body.

## Report structure

Target length: **8-10 A4 pages, not counting the cover.** Every section answers one question.
If a paragraph does not help the reader understand the project or its results, cut it.

| # | Section | Content | Size |
|---|---|---|---|
| 1 | Problem description | the N x N puzzle, goal state, what the program does | ½ page |
| 2 | Agent and environment | goal-based agent, environment properties, PEAS table | ½ page |
| 3 | Problem formulation | states, actions, goal test, path cost; reachable states (n²)!/2; **solvability rule for odd and even widths** with the 2x2 example; Manhattan distance and why it is admissible | 1 page |
| 4 | Algorithms | the 7 algorithms, grouped by the 4 categories: idea in 2-3 sentences each; then **one summary table**: complete / optimal / time / space | 2 pages |
| 5 | Implementation | the dependency diagram `gui -> algorithms -> core`; the algorithm contract; node and time limits; background thread. Short: the report explains ideas, not every file | 1 page |
| 6 | Results | boards used; the table from `report/results/results.md`; the 2 charts | 1½ pages |
| 7 | Comparison and discussion | by pairs: BFS vs DFS, Greedy vs A*, A* vs IDA*, Hill Climbing vs Simulated Annealing; what the 4x4 and 5x5 runs show about exponential growth | 1 page |
| 8 | Conclusion | which algorithm to use when | ¼ page |
| 9 | Screenshots | the images below, each with a one-line caption | 1-2 pages |

Fix the old mix-up: the board called "Medium" in the old report is the one called `HARD` in the
old tests. In the new report, boards are named only as in `report/results/`.

## Screenshots (the team takes them)

Put them in `report/screenshots/` with exactly these names:

| File | What it shows |
|---|---|
| `01-main-window.png` | main window, 3x3 board after a shuffle |
| `02-searching.png` | the "Searching..." animation |
| `03-solved.png` | solved board (green) with the cost and move list |
| `04-hill-climbing-stuck.png` | Hill Climbing stuck (red board) |
| `05-board-4x4.png` | a 4x4 board |
| `06-board-6x6.png` | a 6x6 board |
| `07-limit-reached.png` | BFS on a big board ending with "Limit reached" |
| `08-charts.png` | the comparison charts with all 7 algorithms |

If a file is missing, the build puts a clear placeholder box there
(`[Screenshot 03-solved.png missing]`) and prints a warning. **Never hand in a report that has a
placeholder in it.**

## How to write it

1. Load the **`docx`** skill before writing `build_report.py`.
2. Write `report/REPORT.md` from scratch, using the old report only as a starting point.
   Every number comes from `report/results/`. Every statement about the code is checked against
   the code (constant names and values, algorithm names as shown in the GUI).
3. Run the **`humanizer`** skill on `report/REPORT.md` (file mode). English text only; the cover
   names are not touched.
4. Build the Word file. Restrict `REPORT.md` to what the build supports: headings, paragraphs,
   bold, inline code, bullet lists, tables, code blocks, images. Nothing else.
5. **Look at every page** of `REPORT.docx` as rendered (convert to PDF or images with the docx
   skill tools). If nothing on this machine can render it, ask the user to open it in Word and
   send screenshots of the pages.
6. Go through the checklist below, then hand it to the user to review.

## Zero-mistakes checklist

The report is graded, so every box must be checked.

**Content**
- [ ] Every number matches `report/results/results.md` exactly.
- [ ] Algorithm names are the same everywhere: text, tables, charts, GUI.
- [ ] Every claim about complete / optimal / time / space is correct (compare with Russell &
      Norvig).
- [ ] The solvability rule and the 2x2 example are correct (check them by hand).
- [ ] Limits in the text (`MAX_NODES`, `MAX_SECONDS`) match the code.

**Language**
- [ ] Spelling and grammar checked line by line (run a spell checker if one is available).
- [ ] The same term is used for the same thing everywhere (blank, tile, state, move, expanded
      node).
- [ ] No AI tells left after `humanizer` (no em dashes, no filler, no inflated claims).

**Word layout**
- [ ] The cover matches the spec above. Names and IDs are copied exactly.
- [ ] The body starts on page 2, with page numbers.
- [ ] No heading is alone at the bottom of a page; no table row is split across two pages.
- [ ] Every table and figure fits the page width and is readable when printed in black and white.
- [ ] No screenshot placeholder left.
- [ ] 8-10 pages, not counting the cover.

## Done when

- [ ] `python report/build_report.py` builds `report/REPORT.docx` with no warnings.
- [ ] Every box in the checklist is checked.
- [ ] **The user has read the Word file and approved it.**
