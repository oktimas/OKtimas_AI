"""code-review-graph integration for OKTIMAS.

code-review-graph (MIT) [8] — optional Python package bridge with OKTIMAS memory.
https://github.com/tirth8205/code-review-graph

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CODE_REVIEW_GRAPH_AVAILABLE = False
_CODE_REVIEW_GRAPH_IMPORT_ERROR = None
try:
    import code_review_graph  # type: ignore
    _CODE_REVIEW_GRAPH_AVAILABLE = True
    _CODE_REVIEW_GRAPH_IMPORT_ERROR = None
except BaseException as exc:
    _CODE_REVIEW_GRAPH_AVAILABLE = False
    _CODE_REVIEW_GRAPH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.code_review_graph")
_ENV_REQUIRED = ('CODE_REVIEW_GRAPH_URL',)


def is_code_review_graph_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CODE_REVIEW_GRAPH_AVAILABLE


def code_review_graph_memory_add(text: str, namespace: str = "code_review_graph") -> str:
    """Store a note in the OKTIMAS memory layer under the code-review-graph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def code_review_graph_memory_search(query: str, namespace: str = "code_review_graph", k: int = 3) -> list:
    """Search OKTIMAS memory for code-review-graph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def code_review_graph_get_info() -> dict:
    """Return code-review-graph integration info for discovery/registry."""
    info = {
        "name": "code-review-graph",
        "repo": "https://github.com/tirth8205/code-review-graph",
        "license": "MIT",
        "package": "code-review-graph",
        "available": _CODE_REVIEW_GRAPH_AVAILABLE,
        "load_error": _CODE_REVIEW_GRAPH_IMPORT_ERROR,
        "capabilities": [
            "is_code_review_graph_available",
            "code_review_graph_memory_add",
            "code_review_graph_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_code_review_graph_available",
    "code_review_graph_memory_add",
    "code_review_graph_memory_search",
    "code_review_graph_get_info",
]

if _CODE_REVIEW_GRAPH_AVAILABLE:
    _logger.info("code-review-graph integration loaded")
else:
    _logger.debug("code-review-graph not available - no-op bridge")
