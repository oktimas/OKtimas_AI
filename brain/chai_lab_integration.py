"""Chai-1 integration for OKTIMAS.

Chai-1 (unverified) [1000] — optional Python package bridge with OKTIMAS memory.
https://github.com/chaidiscovery/chai-lab

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHAI_LAB_AVAILABLE = False
_CHAI_LAB_IMPORT_ERROR = None
try:
    import chai_lab  # type: ignore
    _CHAI_LAB_AVAILABLE = True
    _CHAI_LAB_IMPORT_ERROR = None
except BaseException as exc:
    _CHAI_LAB_AVAILABLE = False
    _CHAI_LAB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chai_lab")
_ENV_REQUIRED = ()


def is_chai_lab_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHAI_LAB_AVAILABLE


def chai_lab_memory_add(text: str, namespace: str = "chai_lab") -> str:
    """Store a note in the OKTIMAS memory layer under the Chai-1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chai_lab_memory_search(query: str, namespace: str = "chai_lab", k: int = 3) -> list:
    """Search OKTIMAS memory for Chai-1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chai_lab_get_info() -> dict:
    """Return Chai-1 integration info for discovery/registry."""
    info = {
        "name": "Chai-1",
        "repo": "https://github.com/chaidiscovery/chai-lab",
        "license": "unverified",
        "package": "chai-lab",
        "available": _CHAI_LAB_AVAILABLE,
        "load_error": _CHAI_LAB_IMPORT_ERROR,
        "capabilities": [
            "is_chai_lab_available",
            "chai_lab_memory_add",
            "chai_lab_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chai_lab_available",
    "chai_lab_memory_add",
    "chai_lab_memory_search",
    "chai_lab_get_info",
]

if _CHAI_LAB_AVAILABLE:
    _logger.info("Chai-1 integration loaded")
else:
    _logger.debug("Chai-1 not available - no-op bridge")
