"""UpTrain integration for OKTIMAS.

UpTrain (Apache-2.0) [B218] — optional Python package bridge with OKTIMAS memory.
https://github.com/uptrain-ai/uptrain

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UPTRAIN_AVAILABLE = False
_UPTRAIN_IMPORT_ERROR = None
try:
    import uptrain  # type: ignore
    _UPTRAIN_AVAILABLE = True
    _UPTRAIN_IMPORT_ERROR = None
except Exception as exc:
    _UPTRAIN_AVAILABLE = False
    _UPTRAIN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.uptrain")
_ENV_REQUIRED = ()


def is_uptrain_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UPTRAIN_AVAILABLE


def uptrain_memory_add(text: str, namespace: str = "uptrain") -> str:
    """Store a note in the OKTIMAS memory layer under the UpTrain namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uptrain_memory_search(query: str, namespace: str = "uptrain", k: int = 3) -> list:
    """Search OKTIMAS memory for UpTrain notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uptrain_get_info() -> dict:
    """Return UpTrain integration info for discovery/registry."""
    info = {
        "name": "UpTrain",
        "repo": "https://github.com/uptrain-ai/uptrain",
        "license": "Apache-2.0",
        "package": "uptrain",
        "available": _UPTRAIN_AVAILABLE,
        "load_error": _UPTRAIN_IMPORT_ERROR,
        "capabilities": [
            "is_uptrain_available",
            "uptrain_memory_add",
            "uptrain_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_uptrain_available",
    "uptrain_memory_add",
    "uptrain_memory_search",
    "uptrain_get_info",
]

if _UPTRAIN_AVAILABLE:
    _logger.info("UpTrain integration loaded")
else:
    _logger.debug("UpTrain not available - no-op bridge")
