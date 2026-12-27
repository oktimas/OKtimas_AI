"""lebigot/uncertainties integration for OKTIMAS.

lebigot/uncertainties (Revised BSD License) [1304] — optional Python package bridge with OKTIMAS memory.
https://github.com/lmfit/uncertainties

License: Revised BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UNCERTAINTIES_AVAILABLE = False
_UNCERTAINTIES_IMPORT_ERROR = None
try:
    import uncertainties  # type: ignore
    _UNCERTAINTIES_AVAILABLE = True
    _UNCERTAINTIES_IMPORT_ERROR = None
except BaseException as exc:
    _UNCERTAINTIES_AVAILABLE = False
    _UNCERTAINTIES_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.uncertainties")
_ENV_REQUIRED = ()


def is_uncertainties_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UNCERTAINTIES_AVAILABLE


def uncertainties_memory_add(text: str, namespace: str = "uncertainties") -> str:
    """Store a note in the OKTIMAS memory layer under the lebigot/uncertainties namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uncertainties_memory_search(query: str, namespace: str = "uncertainties", k: int = 3) -> list:
    """Search OKTIMAS memory for lebigot/uncertainties notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uncertainties_get_info() -> dict:
    """Return lebigot/uncertainties integration info for discovery/registry."""
    info = {
        "name": "lebigot/uncertainties",
        "repo": "https://github.com/lmfit/uncertainties",
        "license": "Revised BSD License",
        "package": "uncertainties",
        "available": _UNCERTAINTIES_AVAILABLE,
        "load_error": _UNCERTAINTIES_IMPORT_ERROR,
        "capabilities": [
            "is_uncertainties_available",
            "uncertainties_memory_add",
            "uncertainties_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_uncertainties_available",
    "uncertainties_memory_add",
    "uncertainties_memory_search",
    "uncertainties_get_info",
]

if _UNCERTAINTIES_AVAILABLE:
    _logger.info("lebigot/uncertainties integration loaded")
else:
    _logger.debug("lebigot/uncertainties not available - no-op bridge")
