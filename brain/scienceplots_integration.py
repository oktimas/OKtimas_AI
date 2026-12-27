"""garrettj403/SciencePlots integration for OKTIMAS.

garrettj403/SciencePlots (unverified) [1307] — optional Python package bridge with OKTIMAS memory.
https://github.com/garrettj403/SciencePlots

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCIENCEPLOTS_AVAILABLE = False
_SCIENCEPLOTS_IMPORT_ERROR = None
try:
    import scienceplots  # type: ignore
    _SCIENCEPLOTS_AVAILABLE = True
    _SCIENCEPLOTS_IMPORT_ERROR = None
except BaseException as exc:
    _SCIENCEPLOTS_AVAILABLE = False
    _SCIENCEPLOTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scienceplots")
_ENV_REQUIRED = ()


def is_scienceplots_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCIENCEPLOTS_AVAILABLE


def scienceplots_memory_add(text: str, namespace: str = "scienceplots") -> str:
    """Store a note in the OKTIMAS memory layer under the garrettj403/SciencePlots namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scienceplots_memory_search(query: str, namespace: str = "scienceplots", k: int = 3) -> list:
    """Search OKTIMAS memory for garrettj403/SciencePlots notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scienceplots_get_info() -> dict:
    """Return garrettj403/SciencePlots integration info for discovery/registry."""
    info = {
        "name": "garrettj403/SciencePlots",
        "repo": "https://github.com/garrettj403/SciencePlots",
        "license": "unverified",
        "package": "SciencePlots",
        "available": _SCIENCEPLOTS_AVAILABLE,
        "load_error": _SCIENCEPLOTS_IMPORT_ERROR,
        "capabilities": [
            "is_scienceplots_available",
            "scienceplots_memory_add",
            "scienceplots_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scienceplots_available",
    "scienceplots_memory_add",
    "scienceplots_memory_search",
    "scienceplots_get_info",
]

if _SCIENCEPLOTS_AVAILABLE:
    _logger.info("garrettj403/SciencePlots integration loaded")
else:
    _logger.debug("garrettj403/SciencePlots not available - no-op bridge")
