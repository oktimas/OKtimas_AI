"""GroundingDINO integration for OKTIMAS.

GroundingDINO (Apache-2.0) [303] — optional Python package bridge with OKTIMAS memory.
https://github.com/IDEA-Research/GroundingDINO

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GROUNDINGDINO_AVAILABLE = False
_GROUNDINGDINO_IMPORT_ERROR = None
try:
    import groundingdino  # type: ignore
    _GROUNDINGDINO_AVAILABLE = True
    _GROUNDINGDINO_IMPORT_ERROR = None
except Exception as exc:
    _GROUNDINGDINO_AVAILABLE = False
    _GROUNDINGDINO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.groundingdino")
_ENV_REQUIRED = ()


def is_groundingdino_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GROUNDINGDINO_AVAILABLE


def groundingdino_memory_add(text: str, namespace: str = "groundingdino") -> str:
    """Store a note in the OKTIMAS memory layer under the GroundingDINO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def groundingdino_memory_search(query: str, namespace: str = "groundingdino", k: int = 3) -> list:
    """Search OKTIMAS memory for GroundingDINO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def groundingdino_get_info() -> dict:
    """Return GroundingDINO integration info for discovery/registry."""
    info = {
        "name": "GroundingDINO",
        "repo": "https://github.com/IDEA-Research/GroundingDINO",
        "license": "Apache-2.0",
        "package": "groundingdino",
        "available": _GROUNDINGDINO_AVAILABLE,
        "load_error": _GROUNDINGDINO_IMPORT_ERROR,
        "capabilities": [
            "is_groundingdino_available",
            "groundingdino_memory_add",
            "groundingdino_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_groundingdino_available",
    "groundingdino_memory_add",
    "groundingdino_memory_search",
    "groundingdino_get_info",
]

if _GROUNDINGDINO_AVAILABLE:
    _logger.info("GroundingDINO integration loaded")
else:
    _logger.debug("GroundingDINO not available - no-op bridge")
