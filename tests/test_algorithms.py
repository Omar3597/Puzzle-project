# tests/test_algorithms.py - the framework (base.py), the registry and the algorithms
import ast
import random
import threading
from functools import partial
from pathlib import Path

import pytest

from algorithms import ALGORITHMS
from algorithms.base import LimitReached, SearchStats, run_algorithm
from algorithms.informed import astar, greedy
from algorithms.local_search import hill_climbing, simulated_annealing
from algorithms.memory_bounded import idastar
from algorithms.uninformed import bfs, dfs
from core.puzzle import Puzzle
from tests.helpers import assert_legal_path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Boards with known optimal costs (the same ones the old report used).
EASY_3X3 = (1, 2, 3, 4, 0, 6, 7, 5, 8)      # 2 moves
MEDIUM_3X3 = (8, 1, 3, 4, 0, 2, 7, 6, 5)    # 14 moves
HARD_3X3 = (8, 6, 7, 2, 5, 4, 3, 0, 1)      # 31 moves
OPTIMAL_COSTS = [(3, EASY_3X3, 2), (3, MEDIUM_3X3, 14), (3, HARD_3X3, 31)]

OPTIMAL_ALGORITHMS = [bfs, astar, idastar]
FORBIDDEN_IMPORTS = {"customtkinter", "tkinter", "matplotlib", "gui"}
DEEP_4X4_SEED = 3
DEEP_4X4_MOVES = 80
SMALL_NODE_LIMIT = 1000
HILL_CLIMBING_TRIES = 200
SEED = 0
EXPECTED_ALGORITHM_COUNT = 7


def all_functions():
    return [info.function for info in ALGORITHMS]


# ---------- optimal algorithms ----------

@pytest.mark.parametrize("n, start, cost", OPTIMAL_COSTS)
def test_optimal_algorithms_find_the_known_cost(n, start, cost):
    puzzle = Puzzle(n)
    for algorithm in OPTIMAL_ALGORITHMS:
        result = run_algorithm(algorithm, puzzle, start)
        assert result.solved and result.message == "Solved"
        assert_legal_path(puzzle, result.path, start)
        assert len(result.path) - 1 == cost


@pytest.mark.parametrize("n, moves", [(2, 10), (4, 8), (4, 12)])
def test_optimal_algorithms_agree_on_shuffled_boards(n, moves):
    puzzle = Puzzle(n)
    for seed in range(3):
        start = puzzle.shuffle(moves, random.Random(seed))
        costs = []
        for algorithm in OPTIMAL_ALGORITHMS:
            result = run_algorithm(algorithm, puzzle, start)
            assert result.solved
            assert_legal_path(puzzle, result.path, start)
            costs.append(len(result.path) - 1)
        assert costs[0] == costs[1] == costs[2], costs


def test_start_at_goal_costs_zero():
    puzzle = Puzzle(3)
    for algorithm in all_functions():
        result = run_algorithm(algorithm, puzzle, puzzle.goal)
        assert result.solved and result.path == [puzzle.goal]


# ---------- result fields ----------

def test_result_fields():
    puzzle = Puzzle(3)
    result = run_algorithm(astar, puzzle, MEDIUM_3X3)
    assert result.expanded_nodes > 0
    assert result.time >= 0
    assert 0 < len(result.explored) <= 200
    assert result.explored[0] == MEDIUM_3X3


# ---------- limits and cancel ----------

def test_node_limit_stops_bfs_on_a_deep_4x4():
    puzzle = Puzzle(4)
    start = puzzle.shuffle(DEEP_4X4_MOVES, random.Random(DEEP_4X4_SEED))
    result = run_algorithm(bfs, puzzle, start, max_nodes=SMALL_NODE_LIMIT)
    assert not result.solved
    assert result.message.startswith("Node limit reached")
    assert result.path == [start]
    assert result.expanded_nodes == SMALL_NODE_LIMIT + 1


def test_time_limit_stops_a_search():
    puzzle = Puzzle(4)
    start = puzzle.shuffle(DEEP_4X4_MOVES, random.Random(DEEP_4X4_SEED))
    result = run_algorithm(bfs, puzzle, start, max_seconds=0)
    assert not result.solved
    assert result.message.startswith("Time limit reached")


@pytest.mark.parametrize("algorithm", all_functions())
def test_cancel_event_already_set_stops_every_algorithm(algorithm):
    puzzle = Puzzle(3)
    cancel = threading.Event()
    cancel.set()
    result = run_algorithm(algorithm, puzzle, MEDIUM_3X3, cancel_event=cancel)
    assert not result.solved
    assert result.message == "Cancelled"


def test_stats_raises_limit_reached_directly():
    stats = SearchStats(max_nodes=2)
    stats.expand((1,))
    stats.expand((2,))
    with pytest.raises(LimitReached):
        stats.expand((3,))


def test_unsolvable_board_ends_with_a_limit_not_a_crash():
    puzzle = Puzzle(2)
    unsolvable = (0, 1, 2, 3)
    result = run_algorithm(bfs, puzzle, unsolvable)
    assert not result.solved
    assert result.message == "No solution"  # a 2x2 is small enough to search completely


# ---------- hill climbing ----------

def test_hill_climbing_solves_an_easy_board():
    puzzle = Puzzle(3)
    result = run_algorithm(hill_climbing, puzzle, EASY_3X3)
    assert result.solved
    assert_legal_path(puzzle, result.path, EASY_3X3)


def test_hill_climbing_gets_stuck_on_some_board():
    puzzle = Puzzle(3)
    rng = random.Random(0)
    for _ in range(HILL_CLIMBING_TRIES):
        start = puzzle.shuffle(60, rng)
        result = run_algorithm(hill_climbing, puzzle, start)
        if not result.solved:
            assert result.message == "Stuck at local optimum"
            assert result.path[-1] != puzzle.goal
            assert_legal_path(puzzle, result.path, start)
            return
    pytest.fail("Hill Climbing never got stuck: the test boards are too easy")


# ---------- new algorithms: Greedy and DFS (legal, reach the goal, never beat A*) ----------

@pytest.mark.parametrize("algorithm", [greedy, dfs])
@pytest.mark.parametrize("n, start, cost", OPTIMAL_COSTS)
def test_non_optimal_algorithms_find_a_legal_path_at_least_as_long(algorithm, n, start, cost):
    puzzle = Puzzle(n)
    result = run_algorithm(algorithm, puzzle, start)
    assert result.solved and result.message == "Solved"
    assert result.path[-1] == puzzle.goal
    assert_legal_path(puzzle, result.path, start)
    assert len(result.path) - 1 >= cost


def test_dfs_path_is_far_from_optimal_on_3x3():
    puzzle = Puzzle(3)
    result = run_algorithm(dfs, puzzle, MEDIUM_3X3)
    assert result.solved
    assert len(result.path) - 1 > 100 * 14  # thousands of moves for a 14-move puzzle


def test_greedy_solves_a_5x5():
    puzzle = Puzzle(5)
    start = puzzle.shuffle(30, random.Random(SEED))
    result = run_algorithm(greedy, puzzle, start)
    assert result.solved
    assert_legal_path(puzzle, result.path, start)


def test_dfs_node_limit_on_a_deep_4x4():
    puzzle = Puzzle(4)
    start = puzzle.shuffle(DEEP_4X4_MOVES, random.Random(DEEP_4X4_SEED))
    result = run_algorithm(dfs, puzzle, start, max_nodes=SMALL_NODE_LIMIT)
    assert not result.solved
    assert result.message.startswith("Node limit reached")


# ---------- new algorithm: Simulated Annealing ----------

def seeded_annealing(seed=SEED):
    return partial(simulated_annealing, rng=random.Random(seed))


def test_simulated_annealing_solves_an_easy_3x3():
    puzzle = Puzzle(3)
    result = run_algorithm(seeded_annealing(), puzzle, EASY_3X3)
    assert result.solved
    assert_legal_path(puzzle, result.path, EASY_3X3)


def test_simulated_annealing_is_repeatable_with_a_seed():
    puzzle = Puzzle(3)
    first = run_algorithm(seeded_annealing(5), puzzle, MEDIUM_3X3)
    second = run_algorithm(seeded_annealing(5), puzzle, MEDIUM_3X3)
    assert first.path == second.path


def test_simulated_annealing_escapes_where_hill_climbing_gets_stuck():
    puzzle = Puzzle(3)
    rng = random.Random(SEED)
    for _ in range(HILL_CLIMBING_TRIES):
        start = puzzle.shuffle(60, rng)
        if run_algorithm(hill_climbing, puzzle, start).solved:
            continue
        result = run_algorithm(seeded_annealing(), puzzle, start)
        assert result.solved
        assert_legal_path(puzzle, result.path, start)
        return
    pytest.fail("Hill Climbing never got stuck: the test boards are too easy")


def test_simulated_annealing_reports_when_it_cools_down_without_the_goal():
    puzzle = Puzzle(3)
    result = run_algorithm(partial(simulated_annealing, rng=random.Random(SEED), max_steps=5),
                           puzzle, MEDIUM_3X3)
    assert not result.solved
    assert result.message == "Did not reach the goal (T cooled down)"
    assert_legal_path(puzzle, result.path, MEDIUM_3X3)


# ---------- registry ----------

def test_registry_has_all_seven_algorithms():
    assert len(ALGORITHMS) == EXPECTED_ALGORITHM_COUNT
    categories = [info.category for info in ALGORITHMS]
    assert categories == ["Uninformed", "Uninformed", "Informed", "Informed",
                          "Memory-bounded", "Local search", "Local search"]


def test_registry_entries_are_complete():
    names = [info.name for info in ALGORITHMS]
    assert len(names) == len(set(names))
    for info in ALGORITHMS:
        assert info.short and info.category and callable(info.function)


# ---------- isolation rule ----------

def imported_top_level_names(source_file):
    names = set()
    for node in ast.walk(ast.parse(source_file.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


def test_core_and_algorithms_never_import_gui_libraries():
    source_files = list((PROJECT_ROOT / "core").glob("*.py")) + \
                   list((PROJECT_ROOT / "algorithms").glob("*.py"))
    assert source_files
    for source_file in source_files:
        bad = imported_top_level_names(source_file) & FORBIDDEN_IMPORTS
        assert not bad, f"{source_file.name} imports {bad}"


def test_core_imports_nothing_from_the_project():
    for source_file in (PROJECT_ROOT / "core").glob("*.py"):
        imports = imported_top_level_names(source_file)
        assert not imports & {"algorithms", "gui", "core"}, source_file.name
