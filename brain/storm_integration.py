"""STORM integration for OKTIMAS.

STORM (MIT) [B92] — optional Python package bridge with OKTIMAS memory.
https://github.com/stanford-oval/storm

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STORM_AVAILABLE = False
_STORM_IMPORT_ERROR = None
try:
    import knowledge_storm  # type: ignore
    _STORM_AVAILABLE = True
    _STORM_IMPORT_ERROR = None
except Exception as exc:
    _STORM_AVAILABLE = False
    _STORM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.storm")
_ENV_REQUIRED = ()


def is_storm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STORM_AVAILABLE


def storm_memory_add(text: str, namespace: str = "storm") -> str:
    """Store a note in the OKTIMAS memory layer under the STORM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def storm_memory_search(query: str, namespace: str = "storm", k: int = 3) -> list:
    """Search OKTIMAS memory for STORM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def storm_get_info() -> dict:
    """Return STORM integration info for discovery/registry."""
    info = {
        "name": "STORM",
        "repo": "https://github.com/stanford-oval/storm",
        "license": "MIT",
        "package": "knowledge-storm",
        "available": _STORM_AVAILABLE,
        "load_error": _STORM_IMPORT_ERROR,
        "capabilities": [
            "is_storm_available",
            "storm_memory_add",
            "storm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_storm_available",
    "storm_memory_add",
    "storm_memory_search",
    "storm_get_info",
]

if _STORM_AVAILABLE:
    _logger.info("STORM integration loaded")
else:
    _logger.debug("STORM not available - no-op bridge")
