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
| 3 | Artificial Intelligence - Practical Project | regular, small (no course code) |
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

Target length: **5-6 A4 pages, not counting the cover.** The team has to study it, so it must stay
short without losing content: tables instead of paragraphs where possible, one idea per
paragraph, no repetition between sections. If a sentence does not help the reader understand the
project or its results, cut it.

| # | Section | Content | Size |
|---|---|---|---|
| 1 | Problem and agent | the N x N puzzle and its goal; what the program does; goal-based agent; environment properties in one line; compact PEAS table | ¾ page |
| 2 | Problem formulation | states, actions, goal test, path cost; reachable states (n²)!/2; **solvability rule for odd and even widths** with the 2x2 example; Manhattan distance and why it is admissible | ¾ page |
| 3 | Algorithms | the 7 algorithms by category, 2-3 sentences each; then **one summary table**: complete / optimal / time / space | 1½ pages |
| 4 | Implementation | the dependency diagram `gui -> algorithms -> core`; node and time limits; background thread; screenshot 1 | ¾ page |
| 5 | Results | the two tables from `report/results/` and the nodes chart; screenshot 2 | 1¼ pages |
| 6 | Discussion and conclusion | one line per pair: BFS vs DFS, Greedy vs A*, A* vs IDA*, HC vs SA; what the 4x4 and 5x5 runs show about exponential growth; which algorithm to use when | ¾ page |

There is no separate screenshots section: each screenshot sits in the section it supports.

Fix the old mix-up: the board called "Medium" in the old report is the one called `HARD` in the
old tests. In the new report, boards are named only as in `report/results/`.

## Screenshots (the team takes them)

The agent took both screenshots from the running app (`report/screenshots/`), with the
settings described in the figure captions. The team may replace them with their own,
under the same file names, and run the build again.

Only 2, because the instructor sees the app running on the laptop. Put them in
`report/screenshots/` with exactly these names:

| File | What it shows | Used in |
|---|---|---|
| `01-solved.png` | the whole window: a solved 3x3 board (green), the move list, and the charts filled with all 7 algorithms | section 4 |
| `02-limit-reached.png` | the whole window: a 4x4 or 5x5 board where BFS ended with "Limit reached" | section 5 |

If a file is missing, the build puts a clear placeholder box there
(`[Screenshot 01-solved.png missing]`) and prints a warning. **Never hand in a report that has a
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
- [x] Every number matches the files in `report/results/` exactly.
- [x] Algorithm names are the same everywhere: text, tables, charts, GUI.
- [x] Every claim about complete / optimal / time / space is correct (compare with Russell &
      Norvig).
- [x] The solvability rule and the 2x2 example are correct (check them by hand).
- [x] Limits in the text (`MAX_NODES`, `MAX_SECONDS`) match the code.

**Language**
- [x] Spelling and grammar checked line by line (run a spell checker if one is available).
- [x] The same term is used for the same thing everywhere (blank, tile, state, move, expanded
      node).
- [x] No AI tells left after `humanizer` (no em dashes, no filler, no inflated claims).

**Word layout**
- [x] The cover matches the spec above. Names and IDs are copied exactly.
- [x] The body starts on page 2, with page numbers.
- [x] No heading is alone at the bottom of a page; no table row is split across two pages.
- [x] Every table and figure fits the page width and is readable when printed in black and white.
- [x] No screenshot placeholder left.
- [x] 5-6 pages, not counting the cover.

## Done when

- [x] `python report/build_report.py` builds `report/REPORT.docx` with no warnings.
- [x] Every box in the checklist is checked.
- [x] **The user has read the Word file and approved it.**
