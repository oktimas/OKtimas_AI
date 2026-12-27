"""Giskard integration for OKTIMAS.

Giskard (Apache Software License 2.0) [1177] — optional Python package bridge with OKTIMAS memory.
https://github.com/Giskard-AI/giskard-oss

License: Apache Software License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GISKARD_2_AVAILABLE = False
_GISKARD_2_IMPORT_ERROR = None
try:
    import giskard  # type: ignore
    _GISKARD_2_AVAILABLE = True
    _GISKARD_2_IMPORT_ERROR = None
except BaseException as exc:
    _GISKARD_2_AVAILABLE = False
    _GISKARD_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.giskard_2")
_ENV_REQUIRED = ()


def is_giskard_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GISKARD_2_AVAILABLE


def giskard_2_memory_add(text: str, namespace: str = "giskard_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Giskard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def giskard_2_memory_search(query: str, namespace: str = "giskard_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Giskard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def giskard_2_get_info() -> dict:
    """Return Giskard integration info for discovery/registry."""
    info = {
        "name": "Giskard",
        "repo": "https://github.com/Giskard-AI/giskard-oss",
        "license": "Apache Software License 2.0",
        "package": "giskard",
        "available": _GISKARD_2_AVAILABLE,
        "load_error": _GISKARD_2_IMPORT_ERROR,
        "capabilities": [
            "is_giskard_2_available",
            "giskard_2_memory_add",
            "giskard_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_giskard_2_available",
    "giskard_2_memory_add",
    "giskard_2_memory_search",
    "giskard_2_get_info",
]

if _GISKARD_2_AVAILABLE:
    _logger.info("Giskard integration loaded")
else:
    _logger.debug("Giskard not available - no-op bridge")
