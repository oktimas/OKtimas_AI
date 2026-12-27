"""LMQL integration for OKTIMAS.

LMQL (Apache-2.0) [B41] — optional Python package bridge with OKTIMAS memory.
https://github.com/eth-sri/lmql

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LMQL_AVAILABLE = False
_LMQL_IMPORT_ERROR = None
try:
    import lmql  # type: ignore
    _LMQL_AVAILABLE = True
    _LMQL_IMPORT_ERROR = None
except Exception as exc:
    _LMQL_AVAILABLE = False
    _LMQL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lmql")
_ENV_REQUIRED = ()


def is_lmql_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LMQL_AVAILABLE


def lmql_memory_add(text: str, namespace: str = "lmql") -> str:
    """Store a note in the OKTIMAS memory layer under the LMQL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lmql_memory_search(query: str, namespace: str = "lmql", k: int = 3) -> list:
    """Search OKTIMAS memory for LMQL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lmql_get_info() -> dict:
    """Return LMQL integration info for discovery/registry."""
    info = {
        "name": "LMQL",
        "repo": "https://github.com/eth-sri/lmql",
        "license": "Apache-2.0",
        "package": "lmql",
        "available": _LMQL_AVAILABLE,
        "load_error": _LMQL_IMPORT_ERROR,
        "capabilities": [
            "is_lmql_available",
            "lmql_memory_add",
            "lmql_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lmql_available",
    "lmql_memory_add",
    "lmql_memory_search",
    "lmql_get_info",
]

if _LMQL_AVAILABLE:
    _logger.info("LMQL integration loaded")
else:
    _logger.debug("LMQL not available - no-op bridge")
