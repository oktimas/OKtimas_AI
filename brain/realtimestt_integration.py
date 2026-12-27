"""RealtimeSTT integration for OKTIMAS.

RealtimeSTT (Apache-2.0) [704] — optional Python package bridge with OKTIMAS memory.
https://github.com/KoljaB/RealtimeSTT

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_REALTIMESTT_AVAILABLE = False
_REALTIMESTT_IMPORT_ERROR = None
try:
    import RealtimeSTT  # type: ignore
    _REALTIMESTT_AVAILABLE = True
    _REALTIMESTT_IMPORT_ERROR = None
except BaseException as exc:
    _REALTIMESTT_AVAILABLE = False
    _REALTIMESTT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.realtimestt")
_ENV_REQUIRED = ()


def is_realtimestt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _REALTIMESTT_AVAILABLE


def realtimestt_memory_add(text: str, namespace: str = "realtimestt") -> str:
    """Store a note in the OKTIMAS memory layer under the RealtimeSTT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def realtimestt_memory_search(query: str, namespace: str = "realtimestt", k: int = 3) -> list:
    """Search OKTIMAS memory for RealtimeSTT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def realtimestt_get_info() -> dict:
    """Return RealtimeSTT integration info for discovery/registry."""
    info = {
        "name": "RealtimeSTT",
        "repo": "https://github.com/KoljaB/RealtimeSTT",
        "license": "Apache-2.0",
        "package": "RealtimeSTT",
        "available": _REALTIMESTT_AVAILABLE,
        "load_error": _REALTIMESTT_IMPORT_ERROR,
        "capabilities": [
            "is_realtimestt_available",
            "realtimestt_memory_add",
            "realtimestt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_realtimestt_available",
    "realtimestt_memory_add",
    "realtimestt_memory_search",
    "realtimestt_get_info",
]

if _REALTIMESTT_AVAILABLE:
    _logger.info("RealtimeSTT integration loaded")
else:
    _logger.debug("RealtimeSTT not available - no-op bridge")
