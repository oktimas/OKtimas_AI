"""txtai integration for OKTIMAS.

txtai (Apache-2.0) [B252] — optional Python package bridge with OKTIMAS memory.
https://github.com/neuml/txtai

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TXTAI_AVAILABLE = False
_TXTAI_IMPORT_ERROR = None
try:
    import txtai  # type: ignore
    _TXTAI_AVAILABLE = True
    _TXTAI_IMPORT_ERROR = None
except Exception as exc:
    _TXTAI_AVAILABLE = False
    _TXTAI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.txtai")
_ENV_REQUIRED = ()


def is_txtai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TXTAI_AVAILABLE


def txtai_memory_add(text: str, namespace: str = "txtai") -> str:
    """Store a note in the OKTIMAS memory layer under the txtai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def txtai_memory_search(query: str, namespace: str = "txtai", k: int = 3) -> list:
    """Search OKTIMAS memory for txtai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def txtai_get_info() -> dict:
    """Return txtai integration info for discovery/registry."""
    info = {
        "name": "txtai",
        "repo": "https://github.com/neuml/txtai",
        "license": "Apache-2.0",
        "package": "txtai",
        "available": _TXTAI_AVAILABLE,
        "load_error": _TXTAI_IMPORT_ERROR,
        "capabilities": [
            "is_txtai_available",
            "txtai_memory_add",
            "txtai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_txtai_available",
    "txtai_memory_add",
    "txtai_memory_search",
    "txtai_get_info",
]

if _TXTAI_AVAILABLE:
    _logger.info("txtai integration loaded")
else:
    _logger.debug("txtai not available - no-op bridge")
