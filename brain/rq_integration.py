"""RQ integration for OKTIMAS.

RQ (BSD License) [550] — optional Python package bridge with OKTIMAS memory.
https://github.com/rq/rq

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RQ_AVAILABLE = False
_RQ_IMPORT_ERROR = None
try:
    import rq  # type: ignore
    _RQ_AVAILABLE = True
    _RQ_IMPORT_ERROR = None
except BaseException as exc:
    _RQ_AVAILABLE = False
    _RQ_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rq")
_ENV_REQUIRED = ()


def is_rq_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RQ_AVAILABLE


def rq_memory_add(text: str, namespace: str = "rq") -> str:
    """Store a note in the OKTIMAS memory layer under the RQ namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rq_memory_search(query: str, namespace: str = "rq", k: int = 3) -> list:
    """Search OKTIMAS memory for RQ notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rq_get_info() -> dict:
    """Return RQ integration info for discovery/registry."""
    info = {
        "name": "RQ",
        "repo": "https://github.com/rq/rq",
        "license": "BSD License",
        "package": "rq",
        "available": _RQ_AVAILABLE,
        "load_error": _RQ_IMPORT_ERROR,
        "capabilities": [
            "is_rq_available",
            "rq_memory_add",
            "rq_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rq_available",
    "rq_memory_add",
    "rq_memory_search",
    "rq_get_info",
]

if _RQ_AVAILABLE:
    _logger.info("RQ integration loaded")
else:
    _logger.debug("RQ not available - no-op bridge")
