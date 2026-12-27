"""trulens integration for OKTIMAS.

trulens (MIT) [96] — optional Python package bridge with OKTIMAS memory.
https://github.com/truera/trulens

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TRULENS_AVAILABLE = False
_TRULENS_IMPORT_ERROR = None
try:
    import trulens  # type: ignore
    _TRULENS_AVAILABLE = True
    _TRULENS_IMPORT_ERROR = None
except BaseException as exc:
    _TRULENS_AVAILABLE = False
    _TRULENS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.trulens")
_ENV_REQUIRED = ('TRULENS_URL',)


def is_trulens_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TRULENS_AVAILABLE


def trulens_memory_add(text: str, namespace: str = "trulens") -> str:
    """Store a note in the OKTIMAS memory layer under the trulens namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trulens_memory_search(query: str, namespace: str = "trulens", k: int = 3) -> list:
    """Search OKTIMAS memory for trulens notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trulens_get_info() -> dict:
    """Return trulens integration info for discovery/registry."""
    info = {
        "name": "trulens",
        "repo": "https://github.com/truera/trulens",
        "license": "MIT",
        "package": "trulens",
        "available": _TRULENS_AVAILABLE,
        "load_error": _TRULENS_IMPORT_ERROR,
        "capabilities": [
            "is_trulens_available",
            "trulens_memory_add",
            "trulens_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_trulens_available",
    "trulens_memory_add",
    "trulens_memory_search",
    "trulens_get_info",
]

if _TRULENS_AVAILABLE:
    _logger.info("trulens integration loaded")
else:
    _logger.debug("trulens not available - no-op bridge")
