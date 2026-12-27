"""dorianbrown/rank_bm25 integration for OKTIMAS.

dorianbrown/rank_bm25 (Apache-2.0) [1667] — optional Python package bridge with OKTIMAS memory.
https://github.com/dorianbrown/rank_bm25

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RANK_BM25_AVAILABLE = False
_RANK_BM25_IMPORT_ERROR = None
try:
    import rank_bm25  # type: ignore
    _RANK_BM25_AVAILABLE = True
    _RANK_BM25_IMPORT_ERROR = None
except Exception as exc:
    _RANK_BM25_AVAILABLE = False
    _RANK_BM25_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rank_bm25")
_ENV_REQUIRED = ()


def is_rank_bm25_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RANK_BM25_AVAILABLE


def rank_bm25_memory_add(text: str, namespace: str = "rank_bm25") -> str:
    """Store a note in the OKTIMAS memory layer under the dorianbrown/rank_bm25 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rank_bm25_memory_search(query: str, namespace: str = "rank_bm25", k: int = 3) -> list:
    """Search OKTIMAS memory for dorianbrown/rank_bm25 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rank_bm25_get_info() -> dict:
    """Return dorianbrown/rank_bm25 integration info for discovery/registry."""
    info = {
        "name": "dorianbrown/rank_bm25",
        "repo": "https://github.com/dorianbrown/rank_bm25",
        "license": "Apache-2.0",
        "package": "rank_bm25",
        "available": _RANK_BM25_AVAILABLE,
        "load_error": _RANK_BM25_IMPORT_ERROR,
        "capabilities": [
            "is_rank_bm25_available",
            "rank_bm25_memory_add",
            "rank_bm25_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rank_bm25_available",
    "rank_bm25_memory_add",
    "rank_bm25_memory_search",
    "rank_bm25_get_info",
]

if _RANK_BM25_AVAILABLE:
    _logger.info("dorianbrown/rank_bm25 integration loaded")
else:
    _logger.debug("dorianbrown/rank_bm25 not available - no-op bridge")
