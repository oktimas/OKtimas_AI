"""SCIP integration for OKTIMAS.

SCIP (MIT) [358] — optional Python package bridge with OKTIMAS memory.
https://github.com/scipopt/scip

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCIP_AVAILABLE = False
_SCIP_IMPORT_ERROR = None
try:
    import pyscipopt  # type: ignore
    _SCIP_AVAILABLE = True
    _SCIP_IMPORT_ERROR = None
except BaseException as exc:
    _SCIP_AVAILABLE = False
    _SCIP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scip")
_ENV_REQUIRED = ()


def is_scip_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCIP_AVAILABLE


def scip_memory_add(text: str, namespace: str = "scip") -> str:
    """Store a note in the OKTIMAS memory layer under the SCIP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scip_memory_search(query: str, namespace: str = "scip", k: int = 3) -> list:
    """Search OKTIMAS memory for SCIP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scip_get_info() -> dict:
    """Return SCIP integration info for discovery/registry."""
    info = {
        "name": "SCIP",
        "repo": "https://github.com/scipopt/scip",
        "license": "MIT",
        "package": "pyscipopt",
        "available": _SCIP_AVAILABLE,
        "load_error": _SCIP_IMPORT_ERROR,
        "capabilities": [
            "is_scip_available",
            "scip_memory_add",
            "scip_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scip_available",
    "scip_memory_add",
    "scip_memory_search",
    "scip_get_info",
]

if _SCIP_AVAILABLE:
    _logger.info("SCIP integration loaded")
else:
    _logger.debug("SCIP not available - no-op bridge")
