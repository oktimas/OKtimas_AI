"""davemlz/eemont integration for OKTIMAS.

davemlz/eemont (MIT License) [1280] — optional Python package bridge with OKTIMAS memory.
https://github.com/davemlz/eemont

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EEMONT_AVAILABLE = False
_EEMONT_IMPORT_ERROR = None
try:
    import eemont  # type: ignore
    _EEMONT_AVAILABLE = True
    _EEMONT_IMPORT_ERROR = None
except BaseException as exc:
    _EEMONT_AVAILABLE = False
    _EEMONT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.eemont")
_ENV_REQUIRED = ()


def is_eemont_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EEMONT_AVAILABLE


def eemont_memory_add(text: str, namespace: str = "eemont") -> str:
    """Store a note in the OKTIMAS memory layer under the davemlz/eemont namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eemont_memory_search(query: str, namespace: str = "eemont", k: int = 3) -> list:
    """Search OKTIMAS memory for davemlz/eemont notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eemont_get_info() -> dict:
    """Return davemlz/eemont integration info for discovery/registry."""
    info = {
        "name": "davemlz/eemont",
        "repo": "https://github.com/davemlz/eemont",
        "license": "MIT License",
        "package": "eemont",
        "available": _EEMONT_AVAILABLE,
        "load_error": _EEMONT_IMPORT_ERROR,
        "capabilities": [
            "is_eemont_available",
            "eemont_memory_add",
            "eemont_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_eemont_available",
    "eemont_memory_add",
    "eemont_memory_search",
    "eemont_get_info",
]

if _EEMONT_AVAILABLE:
    _logger.info("davemlz/eemont integration loaded")
else:
    _logger.debug("davemlz/eemont not available - no-op bridge")
