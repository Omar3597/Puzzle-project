# tests/helpers.py - small checks shared by the test files


def assert_legal_path(puzzle, path, start):
    """The path starts at `start`, and every step is a real neighbor of the one before."""
    assert path[0] == start
    for before, after in zip(path, path[1:]):
        assert after in [child for _, child in puzzle.neighbors(before)]
