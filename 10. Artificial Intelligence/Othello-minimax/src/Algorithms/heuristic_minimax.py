from math import inf

from Algorithms.Minimax import search_value
from Othello import Othello


def heuristic_minimax_search(state: Othello, depth_limit: int) -> tuple | None:
    return heuristic_max_value(state, -inf, inf, 0, depth_limit)[1]


def heuristic_max_value(
    state: Othello, alpha: float, beta: float, depth: int, depth_limit: int
) -> tuple[float, tuple | None]:
    return search_value(state, depth_limit - depth, Othello.heuristic, alpha, beta)


heuristic_min_value = heuristic_max_value
