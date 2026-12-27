"""Databend integration for OKTIMAS.

Databend (Apache-2.0) [450] — optional Python package bridge with OKTIMAS memory.
https://github.com/databendlabs/databend

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DATABEND_AVAILABLE = False
_DATABEND_IMPORT_ERROR = None
try:
    import databend  # type: ignore
    _DATABEND_AVAILABLE = True
    _DATABEND_IMPORT_ERROR = None
except BaseException as exc:
    _DATABEND_AVAILABLE = False
    _DATABEND_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.databend")
_ENV_REQUIRED = ('DATABEND_URL',)


def is_databend_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DATABEND_AVAILABLE


def databend_memory_add(text: str, namespace: str = "databend") -> str:
    """Store a note in the OKTIMAS memory layer under the Databend namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def databend_memory_search(query: str, namespace: str = "databend", k: int = 3) -> list:
    """Search OKTIMAS memory for Databend notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def databend_get_info() -> dict:
    """Return Databend integration info for discovery/registry."""
    info = {
        "name": "Databend",
        "repo": "https://github.com/databendlabs/databend",
        "license": "Apache-2.0",
        "package": "databend",
        "available": _DATABEND_AVAILABLE,
        "load_error": _DATABEND_IMPORT_ERROR,
        "capabilities": [
            "is_databend_available",
            "databend_memory_add",
            "databend_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_databend_available",
    "databend_memory_add",
    "databend_memory_search",
    "databend_get_info",
]

if _DATABEND_AVAILABLE:
    _logger.info("Databend integration loaded")
else:
    _logger.debug("Databend not available - no-op bridge")
