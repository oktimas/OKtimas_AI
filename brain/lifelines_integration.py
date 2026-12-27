"""lifelines integration for OKTIMAS.

lifelines (MIT) [972] — optional Python package bridge with OKTIMAS memory.
https://github.com/CamDavidsonPilon/lifelines

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LIFELINES_AVAILABLE = False
_LIFELINES_IMPORT_ERROR = None
try:
    import lifelines  # type: ignore
    _LIFELINES_AVAILABLE = True
    _LIFELINES_IMPORT_ERROR = None
except BaseException as exc:
    _LIFELINES_AVAILABLE = False
    _LIFELINES_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lifelines")
_ENV_REQUIRED = ()


def is_lifelines_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LIFELINES_AVAILABLE


def lifelines_memory_add(text: str, namespace: str = "lifelines") -> str:
    """Store a note in the OKTIMAS memory layer under the lifelines namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lifelines_memory_search(query: str, namespace: str = "lifelines", k: int = 3) -> list:
    """Search OKTIMAS memory for lifelines notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lifelines_get_info() -> dict:
    """Return lifelines integration info for discovery/registry."""
    info = {
        "name": "lifelines",
        "repo": "https://github.com/CamDavidsonPilon/lifelines",
        "license": "MIT",
        "package": "lifelines",
        "available": _LIFELINES_AVAILABLE,
        "load_error": _LIFELINES_IMPORT_ERROR,
        "capabilities": [
            "is_lifelines_available",
            "lifelines_memory_add",
            "lifelines_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lifelines_available",
    "lifelines_memory_add",
    "lifelines_memory_search",
    "lifelines_get_info",
]

if _LIFELINES_AVAILABLE:
    _logger.info("lifelines integration loaded")
else:
    _logger.debug("lifelines not available - no-op bridge")
