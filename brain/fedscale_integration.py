"""FedScale integration for OKTIMAS.

FedScale (unverified) [411] — optional Python package bridge with OKTIMAS memory.
https://github.com/SymbioticLab/FedScale

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FEDSCALE_AVAILABLE = False
_FEDSCALE_IMPORT_ERROR = None
try:
    import fedscale  # type: ignore
    _FEDSCALE_AVAILABLE = True
    _FEDSCALE_IMPORT_ERROR = None
except BaseException as exc:
    _FEDSCALE_AVAILABLE = False
    _FEDSCALE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fedscale")
_ENV_REQUIRED = ('FEDSCALE_URL',)


def is_fedscale_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FEDSCALE_AVAILABLE


def fedscale_memory_add(text: str, namespace: str = "fedscale") -> str:
    """Store a note in the OKTIMAS memory layer under the FedScale namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fedscale_memory_search(query: str, namespace: str = "fedscale", k: int = 3) -> list:
    """Search OKTIMAS memory for FedScale notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fedscale_get_info() -> dict:
    """Return FedScale integration info for discovery/registry."""
    info = {
        "name": "FedScale",
        "repo": "https://github.com/SymbioticLab/FedScale",
        "license": "unverified",
        "package": "fedscale",
        "available": _FEDSCALE_AVAILABLE,
        "load_error": _FEDSCALE_IMPORT_ERROR,
        "capabilities": [
            "is_fedscale_available",
            "fedscale_memory_add",
            "fedscale_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fedscale_available",
    "fedscale_memory_add",
    "fedscale_memory_search",
    "fedscale_get_info",
]

if _FEDSCALE_AVAILABLE:
    _logger.info("FedScale integration loaded")
else:
    _logger.debug("FedScale not available - no-op bridge")
