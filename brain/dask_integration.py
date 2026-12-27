"""Dask integration for OKTIMAS.

Dask (BSD-3-Clause) [B322] — optional Python package bridge with OKTIMAS memory.
https://github.com/dask/dask

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DASK_AVAILABLE = False
_DASK_IMPORT_ERROR = None
try:
    import dask  # type: ignore
    _DASK_AVAILABLE = True
    _DASK_IMPORT_ERROR = None
except Exception as exc:
    _DASK_AVAILABLE = False
    _DASK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dask")
_ENV_REQUIRED = ()


def is_dask_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DASK_AVAILABLE


def dask_memory_add(text: str, namespace: str = "dask") -> str:
    """Store a note in the OKTIMAS memory layer under the Dask namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dask_memory_search(query: str, namespace: str = "dask", k: int = 3) -> list:
    """Search OKTIMAS memory for Dask notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dask_get_info() -> dict:
    """Return Dask integration info for discovery/registry."""
    info = {
        "name": "Dask",
        "repo": "https://github.com/dask/dask",
        "license": "BSD-3-Clause",
        "package": "dask",
        "available": _DASK_AVAILABLE,
        "load_error": _DASK_IMPORT_ERROR,
        "capabilities": [
            "is_dask_available",
            "dask_memory_add",
            "dask_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dask_available",
    "dask_memory_add",
    "dask_memory_search",
    "dask_get_info",
]

if _DASK_AVAILABLE:
    _logger.info("Dask integration loaded")
else:
    _logger.debug("Dask not available - no-op bridge")
