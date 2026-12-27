"""Tree of Thoughts integration for OKTIMAS.

Provides select Tree of Thoughts (ToT) capabilities integrated into the OKTIMAS
framework. ToT is a deliberate problem-solving framework that explores multiple
reasoning paths, evaluates intermediate thoughts, and searches (BFS/DFS) over a
tree of candidate partial solutions.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/kyegomez/tree-of-thoughts
"""

from __future__ import annotations

import logging

# ToT is a research pipeline (not a pip package); integrate conceptually.
_TOT_AVAILABLE = True

_logger = logging.getLogger("oktimas.tree_of_thoughts")

_STRATEGIES = {
    "bfs": "Breadth-first: expand every level, keep top-k thoughts per depth.",
    "dfs": "Depth-first: follow the most promising branch, backtrack on dead ends.",
}


def is_tree_of_thoughts_available() -> bool:
    """ToT reasoning shim is always available (pure-python orchestration)."""
    return _TOT_AVAILABLE


def tree_of_thoughts_get_info() -> dict:
    """Return Tree of Thoughts integration info."""
    return {
        "name": "Tree of Thoughts",
        "url": "https://github.com/kyegomez/tree-of-thoughts",
        "license": "MIT",
        "available": _TOT_AVAILABLE,
        "strategies": sorted(_STRATEGIES),
        "functions": [
            "is_tree_of_thoughts_available",
            "tree_of_thoughts_get_info",
            "tree_of_thoughts_plan",
            "tree_of_thoughts_memory_add",
            "tree_of_thoughts_memory_search",
        ],
    }


def tree_of_thoughts_plan(problem: str, strategy: str = "bfs", breadth: int = 3,
                          depth: int = 3) -> dict:
    """Produce a ToT plan scaffold (deterministic, offline).

    Returns the search structure the agent should walk: N candidate thoughts per
    level, evaluated and pruned, until a solution state is reached.
    """
    strat = str(strategy or "bfs").strip().lower()
    if strat not in _STRATEGIES:
        strat = "bfs"
    breadth = max(1, min(int(breadth or 3), 8))
    depth = max(1, min(int(depth or 3), 8))
    levels = []
    for level in range(1, depth + 1):
        levels.append({
            "level": level,
            "candidates": breadth,
            "step": f"generate {breadth} candidate thoughts, score each, keep the best",
        })
    return {
        "problem": problem,
        "strategy": strat,
        "strategy_note": _STRATEGIES[strat],
        "breadth": breadth,
        "depth": depth,
        "levels": levels,
        "termination": "stop when a state scores high enough or max depth reached",
    }


def tree_of_thoughts_memory_add(text: str, namespace: str = "tree_of_thoughts") -> str:
    """Store ToT reasoning trace in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tree_of_thoughts_memory_search(query: str, namespace: str = "tree_of_thoughts",
                                   k: int = 3) -> list:
    """Search stored ToT traces via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_tree_of_thoughts_available",
    "tree_of_thoughts_get_info",
    "tree_of_thoughts_plan",
    "tree_of_thoughts_memory_add",
    "tree_of_thoughts_memory_search",
]

_logger.debug("Tree of Thoughts integration loaded (strategies=%s)", sorted(_STRATEGIES))