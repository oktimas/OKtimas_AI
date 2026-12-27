"""marker integration for OKTIMAS.

marker (Apache-2.0) [1534] — optional Python package bridge with OKTIMAS memory.
https://github.com/datalab-to/marker

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MARKER_2_AVAILABLE = False
_MARKER_2_IMPORT_ERROR = None
try:
    import marker  # type: ignore
    _MARKER_2_AVAILABLE = True
    _MARKER_2_IMPORT_ERROR = None
except BaseException as exc:
    _MARKER_2_AVAILABLE = False
    _MARKER_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.marker_2")
_ENV_REQUIRED = ()


def is_marker_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MARKER_2_AVAILABLE


def marker_2_memory_add(text: str, namespace: str = "marker_2") -> str:
    """Store a note in the OKTIMAS memory layer under the marker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marker_2_memory_search(query: str, namespace: str = "marker_2", k: int = 3) -> list:
    """Search OKTIMAS memory for marker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marker_2_get_info() -> dict:
    """Return marker integration info for discovery/registry."""
    info = {
        "name": "marker",
        "repo": "https://github.com/datalab-to/marker",
        "license": "Apache-2.0",
        "package": "marker-pdf",
        "available": _MARKER_2_AVAILABLE,
        "load_error": _MARKER_2_IMPORT_ERROR,
        "capabilities": [
            "is_marker_2_available",
            "marker_2_memory_add",
            "marker_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_marker_2_available",
    "marker_2_memory_add",
    "marker_2_memory_search",
    "marker_2_get_info",
]

if _MARKER_2_AVAILABLE:
    _logger.info("marker integration loaded")
else:
    _logger.debug("marker not available - no-op bridge")
