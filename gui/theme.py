# gui/theme.py - colors, sizes and delays for the whole interface (no logic, imports nothing)

# ---------- window ----------
WINDOW_TITLE = "N-Puzzle AI Solver"
WINDOW_SIZE = "1400x760"
SIDEBAR_WIDTH = 280
BOARD_COLUMN_WIDTH = 520

# ---------- controls ----------
BOARD_SIZES = [2, 3, 4, 5, 6]
DEFAULT_SIZE = 3
MIN_SHUFFLE_MOVES = 1
MAX_SHUFFLE_MOVES = 200
DEFAULT_SHUFFLE_MOVES = 20

# ---------- board ----------
BOARD_PIXELS = 480          # the board always fits in this square, whatever N is
MAX_TILE_PIXELS = 100       # small boards (2x2, 3x3) do not grow past this
TILE_GAP = 4                # space between tiles, on each side
TILE_CORNER_RADIUS = 12
TILE_FONT_RATIO = 0.4       # font size = tile size * this, so numbers scale with the tile
ROW_COLORS = ["#3b82f6", "#8b5cf6", "#ec4899", "#f59e0b", "#10b981", "#06b6d4"]  # one per goal row
BLANK_COLOR = "#1f2937"
GOAL_COLOR = "#16a34a"
STUCK_COLOR = "#dc2626"

# ---------- buttons ----------
RUN_COLOR = "#16a34a"
RUN_HOVER_COLOR = "#15803d"
CANCEL_COLOR = "#dc2626"
CANCEL_HOVER_COLOR = "#b91c1c"

# ---------- charts ----------
CHART_BACKGROUND = "#2b2b2b"
CHART_TEXT = "white"
CHART_BORDER = "#888888"
CHART_FIGURE_SIZE = (5, 5.5)
CATEGORY_COLORS = {
    "Uninformed": "#56b4e9",
    "Informed": "#e69f00",
    "Memory-bounded": "#009e73",
    "Local search": "#cc79a7",
}
UNSOLVED_COLOR = "#6b7280"  # grey + hatch: a failed run never looks like a fast success
UNSOLVED_HATCH = "//"
PATH_BAR_ALPHA = 0.45       # the path-length bar is the faded twin of the nodes bar

# ---------- animation and polling ----------
SEARCH_DELAY = 15           # ms between explored states (fast)
SOLVE_DELAY = 400           # ms between solution moves (slow)
POLL_DELAY = 50             # ms between checks of the worker's result queue
MAX_ANIMATED_MOVES = 100    # longer paths (DFS, Simulated Annealing) skip the move-by-move part
MAX_MOVES_SHOWN = 30        # the move list in the status is cut after this many moves
