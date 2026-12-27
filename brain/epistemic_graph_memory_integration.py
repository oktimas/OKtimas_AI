"""Epistemic-Graph-Memory integration for OKTIMAS.

Epistemic-Graph-Memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/epistemic-graph-memory/epistemic-graph-memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EPISTEMIC_GRAPH_MEMORY_URL',)
_EPISTEMIC_GRAPH_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EPISTEMIC_GRAPH_MEMORY_ENDPOINT = _val
        break
_EPISTEMIC_GRAPH_MEMORY_AVAILABLE = bool(_EPISTEMIC_GRAPH_MEMORY_ENDPOINT)
_EPISTEMIC_GRAPH_MEMORY_IMPORT_ERROR = None if _EPISTEMIC_GRAPH_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Epistemic-Graph-Memory adapter"
)


_logger = logging.getLogger("oktimas.epistemic_graph_memory")


def is_epistemic_graph_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EPISTEMIC_GRAPH_MEMORY_AVAILABLE


def epistemic_graph_memory_memory_add(text: str, namespace: str = "epistemic_graph_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the Epistemic-Graph-Memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def epistemic_graph_memory_memory_search(query: str, namespace: str = "epistemic_graph_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for Epistemic-Graph-Memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def epistemic_graph_memory_get_info() -> dict:
    """Return Epistemic-Graph-Memory integration info for discovery/registry."""
    return {
        "name": "Epistemic-Graph-Memory",
        "repo": "https://github.com/epistemic-graph-memory/epistemic-graph-memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _EPISTEMIC_GRAPH_MEMORY_AVAILABLE,
        "load_error": _EPISTEMIC_GRAPH_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_epistemic_graph_memory_available",
            "epistemic_graph_memory_memory_add",
            "epistemic_graph_memory_memory_search",
        ],
    }


__all__ = [
    "is_epistemic_graph_memory_available",
    "epistemic_graph_memory_memory_add",
    "epistemic_graph_memory_memory_search",
    "epistemic_graph_memory_get_info",
]

if _EPISTEMIC_GRAPH_MEMORY_AVAILABLE:
    _logger.info("Epistemic-Graph-Memory adapter configured")
else:
    _logger.debug("Epistemic-Graph-Memory adapter not configured")
