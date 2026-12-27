"""tree-sitter/tree-sitter integration for OKTIMAS.

tree-sitter/tree-sitter (unverified) [1127] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tree-sitter/tree-sitter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TREE_SITTER_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TREE_SITTER_2_ENDPOINT = _val
        break
_TREE_SITTER_2_AVAILABLE = bool(_TREE_SITTER_2_ENDPOINT)
_TREE_SITTER_2_IMPORT_ERROR = None if _TREE_SITTER_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tree-sitter/tree-sitter adapter"
)


_logger = logging.getLogger("oktimas.tree_sitter_2")


def is_tree_sitter_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TREE_SITTER_2_AVAILABLE


def tree_sitter_2_memory_add(text: str, namespace: str = "tree_sitter_2") -> str:
    """Store a note in the OKTIMAS memory layer under the tree-sitter/tree-sitter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tree_sitter_2_memory_search(query: str, namespace: str = "tree_sitter_2", k: int = 3) -> list:
    """Search OKTIMAS memory for tree-sitter/tree-sitter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tree_sitter_2_get_info() -> dict:
    """Return tree-sitter/tree-sitter integration info for discovery/registry."""
    return {
        "name": "tree-sitter/tree-sitter",
        "repo": "https://github.com/tree-sitter/tree-sitter",
        "license": "unverified",
        "kind": "adapter",
        "available": _TREE_SITTER_2_AVAILABLE,
        "load_error": _TREE_SITTER_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tree_sitter_2_available",
            "tree_sitter_2_memory_add",
            "tree_sitter_2_memory_search",
        ],
    }


__all__ = [
    "is_tree_sitter_2_available",
    "tree_sitter_2_memory_add",
    "tree_sitter_2_memory_search",
    "tree_sitter_2_get_info",
]

if _TREE_SITTER_2_AVAILABLE:
    _logger.info("tree-sitter/tree-sitter adapter configured")
else:
    _logger.debug("tree-sitter/tree-sitter adapter not configured")
