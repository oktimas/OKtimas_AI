"""Quix Streams integration for OKTIMAS.

Quix Streams (Apache Software License) [428] — optional Python package bridge with OKTIMAS memory.
https://github.com/quixio/quix-streams

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_QUIX_STREAMS_AVAILABLE = False
_QUIX_STREAMS_IMPORT_ERROR = None
try:
    import quixstreams  # type: ignore
    _QUIX_STREAMS_AVAILABLE = True
    _QUIX_STREAMS_IMPORT_ERROR = None
except BaseException as exc:
    _QUIX_STREAMS_AVAILABLE = False
    _QUIX_STREAMS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.quix_streams")
_ENV_REQUIRED = ('QUIX_STREAMS_URL',)


def is_quix_streams_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _QUIX_STREAMS_AVAILABLE


def quix_streams_memory_add(text: str, namespace: str = "quix_streams") -> str:
    """Store a note in the OKTIMAS memory layer under the Quix Streams namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quix_streams_memory_search(query: str, namespace: str = "quix_streams", k: int = 3) -> list:
    """Search OKTIMAS memory for Quix Streams notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quix_streams_get_info() -> dict:
    """Return Quix Streams integration info for discovery/registry."""
    info = {
        "name": "Quix Streams",
        "repo": "https://github.com/quixio/quix-streams",
        "license": "Apache Software License",
        "package": "quixstreams",
        "available": _QUIX_STREAMS_AVAILABLE,
        "load_error": _QUIX_STREAMS_IMPORT_ERROR,
        "capabilities": [
            "is_quix_streams_available",
            "quix_streams_memory_add",
            "quix_streams_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_quix_streams_available",
    "quix_streams_memory_add",
    "quix_streams_memory_search",
    "quix_streams_get_info",
]

if _QUIX_STREAMS_AVAILABLE:
    _logger.info("Quix Streams integration loaded")
else:
    _logger.debug("Quix Streams not available - no-op bridge")
