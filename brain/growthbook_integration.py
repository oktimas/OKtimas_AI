"""GrowthBook integration for OKTIMAS.

GrowthBook (MIT) [735] — optional Python package bridge with OKTIMAS memory.
https://github.com/growthbook/growthbook

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GROWTHBOOK_AVAILABLE = False
_GROWTHBOOK_IMPORT_ERROR = None
try:
    import growthbook  # type: ignore
    _GROWTHBOOK_AVAILABLE = True
    _GROWTHBOOK_IMPORT_ERROR = None
except BaseException as exc:
    _GROWTHBOOK_AVAILABLE = False
    _GROWTHBOOK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.growthbook")
_ENV_REQUIRED = ()


def is_growthbook_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GROWTHBOOK_AVAILABLE


def growthbook_memory_add(text: str, namespace: str = "growthbook") -> str:
    """Store a note in the OKTIMAS memory layer under the GrowthBook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def growthbook_memory_search(query: str, namespace: str = "growthbook", k: int = 3) -> list:
    """Search OKTIMAS memory for GrowthBook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def growthbook_get_info() -> dict:
    """Return GrowthBook integration info for discovery/registry."""
    info = {
        "name": "GrowthBook",
        "repo": "https://github.com/growthbook/growthbook",
        "license": "MIT",
        "package": "growthbook",
        "available": _GROWTHBOOK_AVAILABLE,
        "load_error": _GROWTHBOOK_IMPORT_ERROR,
        "capabilities": [
            "is_growthbook_available",
            "growthbook_memory_add",
            "growthbook_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_growthbook_available",
    "growthbook_memory_add",
    "growthbook_memory_search",
    "growthbook_get_info",
]

if _GROWTHBOOK_AVAILABLE:
    _logger.info("GrowthBook integration loaded")
else:
    _logger.debug("GrowthBook not available - no-op bridge")
