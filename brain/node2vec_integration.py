"""node2vec integration for OKTIMAS.

node2vec (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aditya-grover/node2vec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NODE2VEC_URL',)
_NODE2VEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NODE2VEC_ENDPOINT = _val
        break
_NODE2VEC_AVAILABLE = bool(_NODE2VEC_ENDPOINT)
_NODE2VEC_IMPORT_ERROR = None if _NODE2VEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the node2vec adapter"
)


_logger = logging.getLogger("oktimas.node2vec")


def is_node2vec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NODE2VEC_AVAILABLE


def node2vec_memory_add(text: str, namespace: str = "node2vec") -> str:
    """Store a note in the OKTIMAS memory layer under the node2vec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def node2vec_memory_search(query: str, namespace: str = "node2vec", k: int = 3) -> list:
    """Search OKTIMAS memory for node2vec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def node2vec_get_info() -> dict:
    """Return node2vec integration info for discovery/registry."""
    return {
        "name": "node2vec",
        "repo": "https://github.com/aditya-grover/node2vec",
        "license": "unverified",
        "kind": "adapter",
        "available": _NODE2VEC_AVAILABLE,
        "load_error": _NODE2VEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_node2vec_available",
            "node2vec_memory_add",
            "node2vec_memory_search",
        ],
    }


__all__ = [
    "is_node2vec_available",
    "node2vec_memory_add",
    "node2vec_memory_search",
    "node2vec_get_info",
]

if _NODE2VEC_AVAILABLE:
    _logger.info("node2vec adapter configured")
else:
    _logger.debug("node2vec adapter not configured")
