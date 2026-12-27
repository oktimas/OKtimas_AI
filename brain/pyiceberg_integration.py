"""Apache Iceberg integration for OKTIMAS.

Apache Iceberg (Apache-2.0) [B281] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/iceberg

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYICEBERG_AVAILABLE = False
_PYICEBERG_IMPORT_ERROR = None
try:
    import pyiceberg  # type: ignore
    _PYICEBERG_AVAILABLE = True
    _PYICEBERG_IMPORT_ERROR = None
except Exception as exc:
    _PYICEBERG_AVAILABLE = False
    _PYICEBERG_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyiceberg")
_ENV_REQUIRED = ()


def is_pyiceberg_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYICEBERG_AVAILABLE


def pyiceberg_memory_add(text: str, namespace: str = "pyiceberg") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Iceberg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyiceberg_memory_search(query: str, namespace: str = "pyiceberg", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Iceberg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyiceberg_get_info() -> dict:
    """Return Apache Iceberg integration info for discovery/registry."""
    info = {
        "name": "Apache Iceberg",
        "repo": "https://github.com/apache/iceberg",
        "license": "Apache-2.0",
        "package": "pyiceberg",
        "available": _PYICEBERG_AVAILABLE,
        "load_error": _PYICEBERG_IMPORT_ERROR,
        "capabilities": [
            "is_pyiceberg_available",
            "pyiceberg_memory_add",
            "pyiceberg_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyiceberg_available",
    "pyiceberg_memory_add",
    "pyiceberg_memory_search",
    "pyiceberg_get_info",
]

if _PYICEBERG_AVAILABLE:
    _logger.info("Apache Iceberg integration loaded")
else:
    _logger.debug("Apache Iceberg not available - no-op bridge")
