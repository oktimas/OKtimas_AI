"""Faust Streaming integration for OKTIMAS.

Faust Streaming (BSD License) [429] — optional Python package bridge with OKTIMAS memory.
https://github.com/faust-streaming/faust

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FAUST_STREAMING_AVAILABLE = False
_FAUST_STREAMING_IMPORT_ERROR = None
try:
    import faust  # type: ignore  # pip package: faust-streaming
    _FAUST_STREAMING_AVAILABLE = True
    _FAUST_STREAMING_IMPORT_ERROR = None
except BaseException as exc:
    _FAUST_STREAMING_AVAILABLE = False
    _FAUST_STREAMING_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.faust_streaming")
_ENV_REQUIRED = ('FAUST_STREAMING_URL',)


def is_faust_streaming_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FAUST_STREAMING_AVAILABLE


def faust_streaming_memory_add(text: str, namespace: str = "faust_streaming") -> str:
    """Store a note in the OKTIMAS memory layer under the Faust Streaming namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def faust_streaming_memory_search(query: str, namespace: str = "faust_streaming", k: int = 3) -> list:
    """Search OKTIMAS memory for Faust Streaming notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def faust_streaming_get_info() -> dict:
    """Return Faust Streaming integration info for discovery/registry."""
    info = {
        "name": "Faust Streaming",
        "repo": "https://github.com/faust-streaming/faust",
        "license": "BSD License",
        "package": "faust-streaming",
        "available": _FAUST_STREAMING_AVAILABLE,
        "load_error": _FAUST_STREAMING_IMPORT_ERROR,
        "capabilities": [
            "is_faust_streaming_available",
            "faust_streaming_memory_add",
            "faust_streaming_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_faust_streaming_available",
    "faust_streaming_memory_add",
    "faust_streaming_memory_search",
    "faust_streaming_get_info",
]

if _FAUST_STREAMING_AVAILABLE:
    _logger.info("Faust Streaming integration loaded")
else:
    _logger.debug("Faust Streaming not available - no-op bridge")
