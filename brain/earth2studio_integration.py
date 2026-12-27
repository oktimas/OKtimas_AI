"""Earth2Studio integration for OKTIMAS.

Earth2Studio (Apache Software License) [842] — optional Python package bridge with OKTIMAS memory.
https://github.com/NVIDIA/earth2studio

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EARTH2STUDIO_AVAILABLE = False
_EARTH2STUDIO_IMPORT_ERROR = None
try:
    import earth2studio  # type: ignore
    _EARTH2STUDIO_AVAILABLE = True
    _EARTH2STUDIO_IMPORT_ERROR = None
except BaseException as exc:
    _EARTH2STUDIO_AVAILABLE = False
    _EARTH2STUDIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.earth2studio")
_ENV_REQUIRED = ()


def is_earth2studio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EARTH2STUDIO_AVAILABLE


def earth2studio_memory_add(text: str, namespace: str = "earth2studio") -> str:
    """Store a note in the OKTIMAS memory layer under the Earth2Studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def earth2studio_memory_search(query: str, namespace: str = "earth2studio", k: int = 3) -> list:
    """Search OKTIMAS memory for Earth2Studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def earth2studio_get_info() -> dict:
    """Return Earth2Studio integration info for discovery/registry."""
    info = {
        "name": "Earth2Studio",
        "repo": "https://github.com/NVIDIA/earth2studio",
        "license": "Apache Software License",
        "package": "earth2studio",
        "available": _EARTH2STUDIO_AVAILABLE,
        "load_error": _EARTH2STUDIO_IMPORT_ERROR,
        "capabilities": [
            "is_earth2studio_available",
            "earth2studio_memory_add",
            "earth2studio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_earth2studio_available",
    "earth2studio_memory_add",
    "earth2studio_memory_search",
    "earth2studio_get_info",
]

if _EARTH2STUDIO_AVAILABLE:
    _logger.info("Earth2Studio integration loaded")
else:
    _logger.debug("Earth2Studio not available - no-op bridge")
