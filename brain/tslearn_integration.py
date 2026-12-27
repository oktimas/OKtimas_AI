"""tslearn integration for OKTIMAS.

tslearn (unverified) [365] — optional Python package bridge with OKTIMAS memory.
https://github.com/tslearn-team/tslearn

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TSLEARN_AVAILABLE = False
_TSLEARN_IMPORT_ERROR = None
try:
    import tslearn  # type: ignore
    _TSLEARN_AVAILABLE = True
    _TSLEARN_IMPORT_ERROR = None
except BaseException as exc:
    _TSLEARN_AVAILABLE = False
    _TSLEARN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tslearn")
_ENV_REQUIRED = ()


def is_tslearn_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TSLEARN_AVAILABLE


def tslearn_memory_add(text: str, namespace: str = "tslearn") -> str:
    """Store a note in the OKTIMAS memory layer under the tslearn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tslearn_memory_search(query: str, namespace: str = "tslearn", k: int = 3) -> list:
    """Search OKTIMAS memory for tslearn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tslearn_get_info() -> dict:
    """Return tslearn integration info for discovery/registry."""
    info = {
        "name": "tslearn",
        "repo": "https://github.com/tslearn-team/tslearn",
        "license": "unverified",
        "package": "tslearn",
        "available": _TSLEARN_AVAILABLE,
        "load_error": _TSLEARN_IMPORT_ERROR,
        "capabilities": [
            "is_tslearn_available",
            "tslearn_memory_add",
            "tslearn_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tslearn_available",
    "tslearn_memory_add",
    "tslearn_memory_search",
    "tslearn_get_info",
]

if _TSLEARN_AVAILABLE:
    _logger.info("tslearn integration loaded")
else:
    _logger.debug("tslearn not available - no-op bridge")
