# algorithms/local_search.py - searches that keep only the current state: Hill Climbing, Simulated Annealing
import math
import random

# Simulated Annealing settings. Tuned on 100 seeded 3x3 shuffles (60 moves each, where Hill
# Climbing gets stuck every time). Every Manhattan step changes the energy by exactly 1, so
# T = 1 already accepts a worse move 37% of the time. The cooling is slow enough that T goes
# from 1 to about 0.2 over MAX_STEPS: with T0 = 10 and cooling 0.999 (T near 0 after 7,000
# steps) it solved only 25 of 100; with these values it solves 100 of 100.
START_TEMPERATURE = 1
COOLING = 0.99997
MIN_TEMPERATURE = 0.01  # below this a worse move is never accepted: stop, it is Hill Climbing now
MAX_STEPS = 50_000


def hill_climbing(puzzle, start, stats):
    """Steepest-ascent Hill Climbing on Manhattan distance.

    Always moves to the best neighbor and stops when no neighbor is strictly better,
    so it can get stuck at a local optimum (this is real, not hidden).
    Complete: no. Optimal: no. Time: O(path length * b). Space: O(1) besides the path.
    """
    state = start
    path = [state]
    while True:
        stats.expand(state)
        if puzzle.is_goal(state):
            return path, "Solved"
        best = min((child for _, child in puzzle.neighbors(state)), key=puzzle.manhattan)
        if puzzle.manhattan(best) >= puzzle.manhattan(state):  # not strictly better
            return path, "Stuck at local optimum"
        state = best
        path.append(state)


def simulated_annealing(puzzle, start, stats, rng=random,
                        start_temperature=START_TEMPERATURE, cooling=COOLING,
                        max_steps=MAX_STEPS):
    """Simulated Annealing: like Hill Climbing, but sometimes accepts a worse move.

    Each step picks a random neighbor. A better (or equal) one is always taken; one that
    is worse by `delta` is taken with probability e^(-delta / T). T starts high (explore,
    almost a random walk) and cools down (exploit, almost Hill Climbing). That is how it
    climbs out of the local optimum where Hill Climbing stops.
    Complete: no (probabilistic). Optimal: no, the path is the real walk and it wanders.
    Time: O(max_steps * b). Space: O(1) besides the path it records.
    `rng` is a parameter so tests and the benchmark can use a seeded random.Random.
    """
    state = start
    path = [state]
    temperature = start_temperature
    for _ in range(max_steps):
        stats.expand(state)
        if puzzle.is_goal(state):
            return path, "Solved"
        if temperature < MIN_TEMPERATURE:
            break
        _, child = rng.choice(puzzle.neighbors(state))
        delta = puzzle.manhattan(child) - puzzle.manhattan(state)
        if delta <= 0 or rng.random() < math.exp(-delta / temperature):
            state = child
            path.append(state)
        temperature *= cooling
    if puzzle.is_goal(state):
        return path, "Solved"
    return path, "Did not reach the goal (T cooled down)"
