"""code-review-graph integration for OKTIMAS.

code-review-graph (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tirth8205/code-review-graph

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIRTH8205_CODE_REVIEW_GRAPH_URL',)
_TIRTH8205_CODE_REVIEW_GRAPH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIRTH8205_CODE_REVIEW_GRAPH_ENDPOINT = _val
        break
_TIRTH8205_CODE_REVIEW_GRAPH_AVAILABLE = bool(_TIRTH8205_CODE_REVIEW_GRAPH_ENDPOINT)
_TIRTH8205_CODE_REVIEW_GRAPH_IMPORT_ERROR = None if _TIRTH8205_CODE_REVIEW_GRAPH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the code-review-graph adapter"
)


_logger = logging.getLogger("oktimas.tirth8205_code_review_graph")


def is_tirth8205_code_review_graph_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIRTH8205_CODE_REVIEW_GRAPH_AVAILABLE


def tirth8205_code_review_graph_memory_add(text: str, namespace: str = "tirth8205_code_review_graph") -> str:
    """Store a note in the OKTIMAS memory layer under the code-review-graph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tirth8205_code_review_graph_memory_search(query: str, namespace: str = "tirth8205_code_review_graph", k: int = 3) -> list:
    """Search OKTIMAS memory for code-review-graph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tirth8205_code_review_graph_get_info() -> dict:
    """Return code-review-graph integration info for discovery/registry."""
    return {
        "name": "code-review-graph",
        "repo": "https://github.com/tirth8205/code-review-graph",
        "license": "MIT",
        "kind": "adapter",
        "available": _TIRTH8205_CODE_REVIEW_GRAPH_AVAILABLE,
        "load_error": _TIRTH8205_CODE_REVIEW_GRAPH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tirth8205_code_review_graph_available",
            "tirth8205_code_review_graph_memory_add",
            "tirth8205_code_review_graph_memory_search",
        ],
    }


__all__ = [
    "is_tirth8205_code_review_graph_available",
    "tirth8205_code_review_graph_memory_add",
    "tirth8205_code_review_graph_memory_search",
    "tirth8205_code_review_graph_get_info",
]

if _TIRTH8205_CODE_REVIEW_GRAPH_AVAILABLE:
    _logger.info("code-review-graph adapter configured")
else:
    _logger.debug("code-review-graph adapter not configured")
