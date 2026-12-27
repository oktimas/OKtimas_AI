"""FedML integration for OKTIMAS.

FedML (Apache 2.0) [405] — optional Python package bridge with OKTIMAS memory.
https://github.com/FedML-AI/FedML

License: Apache 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FEDML_AVAILABLE = False
_FEDML_IMPORT_ERROR = None
try:
    import fedml  # type: ignore
    _FEDML_AVAILABLE = True
    _FEDML_IMPORT_ERROR = None
except BaseException as exc:
    _FEDML_AVAILABLE = False
    _FEDML_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fedml")
_ENV_REQUIRED = ('FEDML_URL',)


def is_fedml_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FEDML_AVAILABLE


def fedml_memory_add(text: str, namespace: str = "fedml") -> str:
    """Store a note in the OKTIMAS memory layer under the FedML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fedml_memory_search(query: str, namespace: str = "fedml", k: int = 3) -> list:
    """Search OKTIMAS memory for FedML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fedml_get_info() -> dict:
    """Return FedML integration info for discovery/registry."""
    info = {
        "name": "FedML",
        "repo": "https://github.com/FedML-AI/FedML",
        "license": "Apache 2.0",
        "package": "fedml",
        "available": _FEDML_AVAILABLE,
        "load_error": _FEDML_IMPORT_ERROR,
        "capabilities": [
            "is_fedml_available",
            "fedml_memory_add",
            "fedml_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fedml_available",
    "fedml_memory_add",
    "fedml_memory_search",
    "fedml_get_info",
]

if _FEDML_AVAILABLE:
    _logger.info("FedML integration loaded")
else:
    _logger.debug("FedML not available - no-op bridge")
