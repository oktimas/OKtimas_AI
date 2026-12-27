"""Galaxy integration for OKTIMAS.

Galaxy (MIT) [1019] — optional Python package bridge with OKTIMAS memory.
https://github.com/galaxyproject/galaxy

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GALAXY_AVAILABLE = False
_GALAXY_IMPORT_ERROR = None
try:
    import galaxy  # type: ignore
    _GALAXY_AVAILABLE = True
    _GALAXY_IMPORT_ERROR = None
except BaseException as exc:
    _GALAXY_AVAILABLE = False
    _GALAXY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.galaxy")
_ENV_REQUIRED = ()


def is_galaxy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GALAXY_AVAILABLE


def galaxy_memory_add(text: str, namespace: str = "galaxy") -> str:
    """Store a note in the OKTIMAS memory layer under the Galaxy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def galaxy_memory_search(query: str, namespace: str = "galaxy", k: int = 3) -> list:
    """Search OKTIMAS memory for Galaxy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def galaxy_get_info() -> dict:
    """Return Galaxy integration info for discovery/registry."""
    info = {
        "name": "Galaxy",
        "repo": "https://github.com/galaxyproject/galaxy",
        "license": "MIT",
        "package": "galaxy",
        "available": _GALAXY_AVAILABLE,
        "load_error": _GALAXY_IMPORT_ERROR,
        "capabilities": [
            "is_galaxy_available",
            "galaxy_memory_add",
            "galaxy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_galaxy_available",
    "galaxy_memory_add",
    "galaxy_memory_search",
    "galaxy_get_info",
]

if _GALAXY_AVAILABLE:
    _logger.info("Galaxy integration loaded")
else:
    _logger.debug("Galaxy not available - no-op bridge")
