"""fastagency integration for OKTIMAS.

fastagency (Apache-2.0) [4] — optional Python package bridge with OKTIMAS memory.
https://github.com/ag2ai/fastagency

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FASTAGENCY_AVAILABLE = False
_FASTAGENCY_IMPORT_ERROR = None
try:
    import fastagency  # type: ignore
    _FASTAGENCY_AVAILABLE = True
    _FASTAGENCY_IMPORT_ERROR = None
except BaseException as exc:
    _FASTAGENCY_AVAILABLE = False
    _FASTAGENCY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fastagency")
_ENV_REQUIRED = ('FASTAGENCY_URL',)


def is_fastagency_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FASTAGENCY_AVAILABLE


def fastagency_memory_add(text: str, namespace: str = "fastagency") -> str:
    """Store a note in the OKTIMAS memory layer under the fastagency namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastagency_memory_search(query: str, namespace: str = "fastagency", k: int = 3) -> list:
    """Search OKTIMAS memory for fastagency notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastagency_get_info() -> dict:
    """Return fastagency integration info for discovery/registry."""
    info = {
        "name": "fastagency",
        "repo": "https://github.com/ag2ai/fastagency",
        "license": "Apache-2.0",
        "package": "fastagency",
        "available": _FASTAGENCY_AVAILABLE,
        "load_error": _FASTAGENCY_IMPORT_ERROR,
        "capabilities": [
            "is_fastagency_available",
            "fastagency_memory_add",
            "fastagency_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fastagency_available",
    "fastagency_memory_add",
    "fastagency_memory_search",
    "fastagency_get_info",
]

if _FASTAGENCY_AVAILABLE:
    _logger.info("fastagency integration loaded")
else:
    _logger.debug("fastagency not available - no-op bridge")
