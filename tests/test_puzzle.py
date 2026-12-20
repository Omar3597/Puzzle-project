# tests/test_puzzle.py - the Puzzle class: goal, moves, heuristic, solvability, shuffle
import random

import pytest

from core.puzzle import Puzzle

SIZES = [2, 3, 4, 5, 6]
SHUFFLES_PER_SIZE = 100
SHUFFLE_MOVES = 60


def state_with_blank_at(puzzle, index):
    """The goal board with the blank swapped into `index` (just to test neighbor counts)."""
    state = list(puzzle.goal)
    blank = state.index(0)
    state[blank], state[index] = state[index], state[blank]
    return tuple(state)


# ---------- goal ----------

@pytest.mark.parametrize("n", [2, 3, 4])
def test_goal(n):
    puzzle = Puzzle(n)
    assert puzzle.goal == tuple(range(1, n * n)) + (0,)
    assert puzzle.is_goal(puzzle.goal)


def test_goal_values():
    assert Puzzle(2).goal == (1, 2, 3, 0)
    assert Puzzle(3).goal == (1, 2, 3, 4, 5, 6, 7, 8, 0)


# ---------- neighbors ----------

@pytest.mark.parametrize("n", [3, 4])
def test_neighbor_counts(n):
    puzzle = Puzzle(n)
    corner = state_with_blank_at(puzzle, 0)
    edge = state_with_blank_at(puzzle, 1)
    center = state_with_blank_at(puzzle, n + 1)
    assert len(puzzle.neighbors(corner)) == 2
    assert len(puzzle.neighbors(edge)) == 3
    assert len(puzzle.neighbors(center)) == 4


def test_neighbors_swap_the_blank():
    puzzle = Puzzle(3)
    state = (1, 2, 3, 4, 0, 6, 7, 5, 8)
    by_move = dict(puzzle.neighbors(state))
    assert by_move["Up"] == (1, 0, 3, 4, 2, 6, 7, 5, 8)
    assert by_move["Down"] == (1, 2, 3, 4, 5, 6, 7, 0, 8)
    assert by_move["Left"] == (1, 2, 3, 0, 4, 6, 7, 5, 8)
    assert by_move["Right"] == (1, 2, 3, 4, 6, 0, 7, 5, 8)


def test_neighbor_order_is_fixed():
    puzzle = Puzzle(3)
    names = [name for name, _ in puzzle.neighbors((1, 2, 3, 4, 0, 6, 7, 5, 8))]
    assert names == ["Up", "Down", "Left", "Right"]


# ---------- manhattan ----------

@pytest.mark.parametrize("n", SIZES)
def test_manhattan_of_goal_is_zero(n):
    puzzle = Puzzle(n)
    assert puzzle.manhattan(puzzle.goal) == 0


def test_manhattan_hand_computed():
    # Every tile is one step before its goal spot, with the blank first.
    # Distances for tiles 1..8: 1, 1, 3, 1, 1, 3, 1, 1  (tiles 3 and 6 wrap to the next row).
    puzzle = Puzzle(3)
    assert puzzle.manhattan((0, 1, 2, 3, 4, 5, 6, 7, 8)) == 12


def test_manhattan_one_move_away_is_one():
    puzzle = Puzzle(4)
    for _, child in puzzle.neighbors(puzzle.goal):
        assert puzzle.manhattan(child) == 1


# ---------- solvability ----------

def test_solvability_2x2():
    puzzle = Puzzle(2)
    # One move from the goal, even though it has 1 inversion.
    assert puzzle.is_solvable((1, 0, 3, 2))
    # Has 0 inversions, but the blank is in the wrong row parity.
    assert not puzzle.is_solvable((0, 1, 2, 3))


def test_solvability_3x3():
    puzzle = Puzzle(3)
    assert puzzle.is_solvable(puzzle.goal)
    assert not puzzle.is_solvable((1, 2, 3, 4, 5, 6, 8, 7, 0))


def test_solvability_4x4_fourteen_fifteen():
    puzzle = Puzzle(4)
    swapped = tuple(range(1, 14)) + (15, 14, 0)
    assert puzzle.is_solvable(puzzle.goal)
    assert not puzzle.is_solvable(swapped)


@pytest.mark.parametrize("n", SIZES)
def test_every_move_keeps_solvability(n):
    # Moves never change solvability, so a random walk from the goal stays solvable.
    puzzle = Puzzle(n)
    rng = random.Random(n)
    state = puzzle.goal
    for _ in range(200):
        state = rng.choice(puzzle.neighbors(state))[1]
        assert puzzle.is_solvable(state)


# ---------- shuffle ----------

@pytest.mark.parametrize("n", SIZES)
def test_shuffle_is_always_solvable(n):
    puzzle = Puzzle(n)
    rng = random.Random(n)
    for _ in range(SHUFFLES_PER_SIZE):
        state = puzzle.shuffle(SHUFFLE_MOVES, rng)
        assert puzzle.is_solvable(state)
        assert sorted(state) == list(range(n * n))


def test_shuffle_with_same_seed_is_repeatable():
    puzzle = Puzzle(4)
    first = puzzle.shuffle(SHUFFLE_MOVES, random.Random(7))
    second = puzzle.shuffle(SHUFFLE_MOVES, random.Random(7))
    assert first == second


def test_shuffle_zero_moves_is_goal():
    puzzle = Puzzle(3)
    assert puzzle.shuffle(0) == puzzle.goal


def test_shuffle_never_undoes_a_move():
    # With no undo, two shuffle steps on a 3x3 can never return to the goal at step 2.
    puzzle = Puzzle(3)
    rng = random.Random(1)
    for _ in range(50):
        assert puzzle.shuffle(2, rng) != puzzle.goal


# ---------- moves_from_path ----------

def test_moves_from_path_4x4():
    puzzle = Puzzle(4)
    path = [puzzle.goal]
    for wanted in ("Up", "Left", "Down", "Right"):
        state = dict(puzzle.neighbors(path[-1]))[wanted]
        path.append(state)
    assert puzzle.moves_from_path(path) == ["Up", "Left", "Down", "Right"]


def test_moves_from_path_2x2():
    puzzle = Puzzle(2)
    path = [puzzle.goal, dict(puzzle.neighbors(puzzle.goal))["Up"]]
    assert puzzle.moves_from_path(path) == ["Up"]


def test_moves_from_empty_or_single_path():
    puzzle = Puzzle(3)
    assert puzzle.moves_from_path([]) == []
    assert puzzle.moves_from_path([puzzle.goal]) == []
