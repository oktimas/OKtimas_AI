"""wireviz/WireViz integration for OKTIMAS.

wireviz/WireViz (GPLv3) [1256] — optional Python package bridge with OKTIMAS memory.
https://github.com/wireviz/WireViz

License: GPLv3. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WIREVIZ_AVAILABLE = False
_WIREVIZ_IMPORT_ERROR = None
try:
    import wireviz  # type: ignore
    _WIREVIZ_AVAILABLE = True
    _WIREVIZ_IMPORT_ERROR = None
except BaseException as exc:
    _WIREVIZ_AVAILABLE = False
    _WIREVIZ_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.wireviz")
_ENV_REQUIRED = ()


def is_wireviz_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WIREVIZ_AVAILABLE


def wireviz_memory_add(text: str, namespace: str = "wireviz") -> str:
    """Store a note in the OKTIMAS memory layer under the wireviz/WireViz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wireviz_memory_search(query: str, namespace: str = "wireviz", k: int = 3) -> list:
    """Search OKTIMAS memory for wireviz/WireViz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wireviz_get_info() -> dict:
    """Return wireviz/WireViz integration info for discovery/registry."""
    info = {
        "name": "wireviz/WireViz",
        "repo": "https://github.com/wireviz/WireViz",
        "license": "GPLv3",
        "package": "wireviz",
        "available": _WIREVIZ_AVAILABLE,
        "load_error": _WIREVIZ_IMPORT_ERROR,
        "capabilities": [
            "is_wireviz_available",
            "wireviz_memory_add",
            "wireviz_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_wireviz_available",
    "wireviz_memory_add",
    "wireviz_memory_search",
    "wireviz_get_info",
]

if _WIREVIZ_AVAILABLE:
    _logger.info("wireviz/WireViz integration loaded")
else:
    _logger.debug("wireviz/WireViz not available - no-op bridge")
