"""Tree-sitter integration for OKTIMAS.

Tree-sitter (MIT License) [478] — optional Python package bridge with OKTIMAS memory.
https://github.com/tree-sitter/tree-sitter

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TREE_SITTER_AVAILABLE = False
_TREE_SITTER_IMPORT_ERROR = None
try:
    import tree_sitter  # type: ignore
    _TREE_SITTER_AVAILABLE = True
    _TREE_SITTER_IMPORT_ERROR = None
except BaseException as exc:
    _TREE_SITTER_AVAILABLE = False
    _TREE_SITTER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tree_sitter")
_ENV_REQUIRED = ()


def is_tree_sitter_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TREE_SITTER_AVAILABLE


def tree_sitter_memory_add(text: str, namespace: str = "tree_sitter") -> str:
    """Store a note in the OKTIMAS memory layer under the Tree-sitter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tree_sitter_memory_search(query: str, namespace: str = "tree_sitter", k: int = 3) -> list:
    """Search OKTIMAS memory for Tree-sitter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tree_sitter_get_info() -> dict:
    """Return Tree-sitter integration info for discovery/registry."""
    info = {
        "name": "Tree-sitter",
        "repo": "https://github.com/tree-sitter/tree-sitter",
        "license": "MIT License",
        "package": "tree-sitter",
        "available": _TREE_SITTER_AVAILABLE,
        "load_error": _TREE_SITTER_IMPORT_ERROR,
        "capabilities": [
            "is_tree_sitter_available",
            "tree_sitter_memory_add",
            "tree_sitter_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tree_sitter_available",
    "tree_sitter_memory_add",
    "tree_sitter_memory_search",
    "tree_sitter_get_info",
]

if _TREE_SITTER_AVAILABLE:
    _logger.info("Tree-sitter integration loaded")
else:
    _logger.debug("Tree-sitter not available - no-op bridge")
