"""urduhack/urduhack integration for OKTIMAS.

urduhack/urduhack (MIT License) [1105] — optional Python package bridge with OKTIMAS memory.
https://github.com/urduhack/urduhack

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_URDUHACK_AVAILABLE = False
_URDUHACK_IMPORT_ERROR = None
try:
    import urduhack  # type: ignore
    _URDUHACK_AVAILABLE = True
    _URDUHACK_IMPORT_ERROR = None
except BaseException as exc:
    _URDUHACK_AVAILABLE = False
    _URDUHACK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.urduhack")
_ENV_REQUIRED = ()


def is_urduhack_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _URDUHACK_AVAILABLE


def urduhack_memory_add(text: str, namespace: str = "urduhack") -> str:
    """Store a note in the OKTIMAS memory layer under the urduhack/urduhack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def urduhack_memory_search(query: str, namespace: str = "urduhack", k: int = 3) -> list:
    """Search OKTIMAS memory for urduhack/urduhack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def urduhack_get_info() -> dict:
    """Return urduhack/urduhack integration info for discovery/registry."""
    info = {
        "name": "urduhack/urduhack",
        "repo": "https://github.com/urduhack/urduhack",
        "license": "MIT License",
        "package": "urduhack",
        "available": _URDUHACK_AVAILABLE,
        "load_error": _URDUHACK_IMPORT_ERROR,
        "capabilities": [
            "is_urduhack_available",
            "urduhack_memory_add",
            "urduhack_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_urduhack_available",
    "urduhack_memory_add",
    "urduhack_memory_search",
    "urduhack_get_info",
]

if _URDUHACK_AVAILABLE:
    _logger.info("urduhack/urduhack integration loaded")
else:
    _logger.debug("urduhack/urduhack not available - no-op bridge")
