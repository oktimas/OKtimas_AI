"""roboflow/supervision integration for OKTIMAS.

roboflow/supervision (unverified) [1243] — optional Python package bridge with OKTIMAS memory.
https://github.com/roboflow/supervision

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SUPERVISION_AVAILABLE = False
_SUPERVISION_IMPORT_ERROR = None
try:
    import supervision  # type: ignore
    _SUPERVISION_AVAILABLE = True
    _SUPERVISION_IMPORT_ERROR = None
except BaseException as exc:
    _SUPERVISION_AVAILABLE = False
    _SUPERVISION_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.supervision")
_ENV_REQUIRED = ()


def is_supervision_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SUPERVISION_AVAILABLE


def supervision_memory_add(text: str, namespace: str = "supervision") -> str:
    """Store a note in the OKTIMAS memory layer under the roboflow/supervision namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def supervision_memory_search(query: str, namespace: str = "supervision", k: int = 3) -> list:
    """Search OKTIMAS memory for roboflow/supervision notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def supervision_get_info() -> dict:
    """Return roboflow/supervision integration info for discovery/registry."""
    info = {
        "name": "roboflow/supervision",
        "repo": "https://github.com/roboflow/supervision",
        "license": "unverified",
        "package": "supervision",
        "available": _SUPERVISION_AVAILABLE,
        "load_error": _SUPERVISION_IMPORT_ERROR,
        "capabilities": [
            "is_supervision_available",
            "supervision_memory_add",
            "supervision_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_supervision_available",
    "supervision_memory_add",
    "supervision_memory_search",
    "supervision_get_info",
]

if _SUPERVISION_AVAILABLE:
    _logger.info("roboflow/supervision integration loaded")
else:
    _logger.debug("roboflow/supervision not available - no-op bridge")
