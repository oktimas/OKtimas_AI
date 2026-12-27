"""PySyft integration for OKTIMAS.

PySyft (Apache-2.0) [408] — optional Python package bridge with OKTIMAS memory.
https://github.com/OpenMined/PySyft

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYSYFT_AVAILABLE = False
_PYSYFT_IMPORT_ERROR = None
try:
    import pysyft  # type: ignore
    _PYSYFT_AVAILABLE = True
    _PYSYFT_IMPORT_ERROR = None
except BaseException as exc:
    _PYSYFT_AVAILABLE = False
    _PYSYFT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pysyft")
_ENV_REQUIRED = ('PYSYFT_URL',)


def is_pysyft_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYSYFT_AVAILABLE


def pysyft_memory_add(text: str, namespace: str = "pysyft") -> str:
    """Store a note in the OKTIMAS memory layer under the PySyft namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pysyft_memory_search(query: str, namespace: str = "pysyft", k: int = 3) -> list:
    """Search OKTIMAS memory for PySyft notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pysyft_get_info() -> dict:
    """Return PySyft integration info for discovery/registry."""
    info = {
        "name": "PySyft",
        "repo": "https://github.com/OpenMined/PySyft",
        "license": "Apache-2.0",
        "package": "pysyft",
        "available": _PYSYFT_AVAILABLE,
        "load_error": _PYSYFT_IMPORT_ERROR,
        "capabilities": [
            "is_pysyft_available",
            "pysyft_memory_add",
            "pysyft_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pysyft_available",
    "pysyft_memory_add",
    "pysyft_memory_search",
    "pysyft_get_info",
]

if _PYSYFT_AVAILABLE:
    _logger.info("PySyft integration loaded")
else:
    _logger.debug("PySyft not available - no-op bridge")
