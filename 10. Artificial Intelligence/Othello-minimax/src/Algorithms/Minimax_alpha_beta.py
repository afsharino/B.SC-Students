from math import inf

from Algorithms.Minimax import search_value
from Othello import Othello


def minimax_search_alpha_beta(state: Othello, depth: int) -> tuple | None:
    return max_value_alpha_beta(state, -inf, inf, depth)[1]


def max_value_alpha_beta(
    state: Othello, alpha: float, beta: float, depth: int
) -> tuple[float, tuple | None]:
    return search_value(state, depth, Othello.utility, alpha, beta)


min_value_alpha_beta = max_value_alpha_beta
