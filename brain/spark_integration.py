"""Apache Spark integration for OKTIMAS.

Apache Spark (Apache-2.0) [B273] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/spark

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SPARK_AVAILABLE = False
_SPARK_IMPORT_ERROR = None
try:
    import pyspark  # type: ignore
    _SPARK_AVAILABLE = True
    _SPARK_IMPORT_ERROR = None
except Exception as exc:
    _SPARK_AVAILABLE = False
    _SPARK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.spark")
_ENV_REQUIRED = ()


def is_spark_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SPARK_AVAILABLE


def spark_memory_add(text: str, namespace: str = "spark") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Spark namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spark_memory_search(query: str, namespace: str = "spark", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Spark notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spark_get_info() -> dict:
    """Return Apache Spark integration info for discovery/registry."""
    info = {
        "name": "Apache Spark",
        "repo": "https://github.com/apache/spark",
        "license": "Apache-2.0",
        "package": "pyspark",
        "available": _SPARK_AVAILABLE,
        "load_error": _SPARK_IMPORT_ERROR,
        "capabilities": [
            "is_spark_available",
            "spark_memory_add",
            "spark_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_spark_available",
    "spark_memory_add",
    "spark_memory_search",
    "spark_get_info",
]

if _SPARK_AVAILABLE:
    _logger.info("Apache Spark integration loaded")
else:
    _logger.debug("Apache Spark not available - no-op bridge")
