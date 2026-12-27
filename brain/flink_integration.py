"""Apache Flink integration for OKTIMAS.

Apache Flink (Apache-2.0) [B274] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/flink

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FLINK_AVAILABLE = False
_FLINK_IMPORT_ERROR = None
try:
    import pyflink  # type: ignore
    _FLINK_AVAILABLE = True
    _FLINK_IMPORT_ERROR = None
except Exception as exc:
    _FLINK_AVAILABLE = False
    _FLINK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.flink")
_ENV_REQUIRED = ()


def is_flink_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FLINK_AVAILABLE


def flink_memory_add(text: str, namespace: str = "flink") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Flink namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flink_memory_search(query: str, namespace: str = "flink", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Flink notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flink_get_info() -> dict:
    """Return Apache Flink integration info for discovery/registry."""
    info = {
        "name": "Apache Flink",
        "repo": "https://github.com/apache/flink",
        "license": "Apache-2.0",
        "package": "apache-flink",
        "available": _FLINK_AVAILABLE,
        "load_error": _FLINK_IMPORT_ERROR,
        "capabilities": [
            "is_flink_available",
            "flink_memory_add",
            "flink_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_flink_available",
    "flink_memory_add",
    "flink_memory_search",
    "flink_get_info",
]

if _FLINK_AVAILABLE:
    _logger.info("Apache Flink integration loaded")
else:
    _logger.debug("Apache Flink not available - no-op bridge")
