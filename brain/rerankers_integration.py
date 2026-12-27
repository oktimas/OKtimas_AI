"""AnswerDotAI/rerankers integration for OKTIMAS.

AnswerDotAI/rerankers (Apache-2.0) [1666] — optional Python package bridge with OKTIMAS memory.
https://github.com/answerdotai/rerankers

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RERANKERS_AVAILABLE = False
_RERANKERS_IMPORT_ERROR = None
try:
    import rerankers  # type: ignore
    _RERANKERS_AVAILABLE = True
    _RERANKERS_IMPORT_ERROR = None
except Exception as exc:
    _RERANKERS_AVAILABLE = False
    _RERANKERS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rerankers")
_ENV_REQUIRED = ()


def is_rerankers_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RERANKERS_AVAILABLE


def rerankers_memory_add(text: str, namespace: str = "rerankers") -> str:
    """Store a note in the OKTIMAS memory layer under the AnswerDotAI/rerankers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rerankers_memory_search(query: str, namespace: str = "rerankers", k: int = 3) -> list:
    """Search OKTIMAS memory for AnswerDotAI/rerankers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rerankers_get_info() -> dict:
    """Return AnswerDotAI/rerankers integration info for discovery/registry."""
    info = {
        "name": "AnswerDotAI/rerankers",
        "repo": "https://github.com/answerdotai/rerankers",
        "license": "Apache-2.0",
        "package": "rerankers",
        "available": _RERANKERS_AVAILABLE,
        "load_error": _RERANKERS_IMPORT_ERROR,
        "capabilities": [
            "is_rerankers_available",
            "rerankers_memory_add",
            "rerankers_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rerankers_available",
    "rerankers_memory_add",
    "rerankers_memory_search",
    "rerankers_get_info",
]

if _RERANKERS_AVAILABLE:
    _logger.info("AnswerDotAI/rerankers integration loaded")
else:
    _logger.debug("AnswerDotAI/rerankers not available - no-op bridge")
