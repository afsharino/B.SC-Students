from math import inf
from typing import Callable

from Othello import Othello


def search_value(
    state: Othello,
    depth: int,
    evaluate: Callable[[Othello], float],
    alpha: float = -inf,
    beta: float = inf,
    *,
    prune: bool = True,
) -> tuple[float, tuple | None]:
    """Evaluate a position from Black's perspective and return its best move."""
    if state.is_terminal():
        return state.utility(), None
    if depth <= 0:
        return evaluate(state), None

    actions = state.actions()
    if not actions:
        value, _ = search_value(
            state.successor(None), depth - 1, evaluate, alpha, beta, prune=prune
        )
        return value, None

    maximizing = state.current_player == 1
    best_value = -inf if maximizing else inf
    best_move = None
    for action in actions:
        value, _ = search_value(
            state.successor(action), depth - 1, evaluate, alpha, beta, prune=prune
        )
        if (maximizing and value > best_value) or (not maximizing and value < best_value):
            best_value, best_move = value, action

        if prune:
            if maximizing:
                alpha = max(alpha, best_value)
            else:
                beta = min(beta, best_value)
            if alpha >= beta:
                break

    return best_value, best_move


def minimax_search(state: Othello, depth: int) -> tuple | None:
    return search_value(state, depth, Othello.utility, prune=False)[1]


def max_value(state: Othello, depth: int) -> tuple[float, tuple | None]:
    return search_value(state, depth, Othello.utility, prune=False)


min_value = max_value
