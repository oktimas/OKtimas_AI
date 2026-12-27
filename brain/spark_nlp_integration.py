"""Spark NLP integration for OKTIMAS.

NLP pipelines on Spark.
https://github.com/JohnSnowLabs/spark-nlp

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SPARK_NLP_AVAILABLE = False
_SPARK_NLP_IMPORT_ERROR = None
try:
    import sparknlp  # type: ignore
    _SPARK_NLP_AVAILABLE = True
    _SPARK_NLP_IMPORT_ERROR = None
except Exception as exc:
    _SPARK_NLP_AVAILABLE = False
    _SPARK_NLP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.spark_nlp")
_ENV_REQUIRED = ()


def is_spark_nlp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SPARK_NLP_AVAILABLE


def spark_nlp_memory_add(text: str, namespace: str = "spark_nlp") -> str:
    """Store a note in the OKTIMAS memory layer under the Spark NLP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spark_nlp_memory_search(query: str, namespace: str = "spark_nlp", k: int = 3) -> list:
    """Search OKTIMAS memory for Spark NLP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spark_nlp_get_info() -> dict:
    """Return Spark NLP integration info for discovery/registry."""
    info = {
        "name": "Spark NLP",
        "repo": "https://github.com/JohnSnowLabs/spark-nlp",
        "license": "Apache-2.0",
        "package": "spark-nlp",
        "available": _SPARK_NLP_AVAILABLE,
        "load_error": _SPARK_NLP_IMPORT_ERROR,
        "capabilities": [
            "is_spark_nlp_available",
            "spark_nlp_memory_add",
            "spark_nlp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_spark_nlp_available",
    "spark_nlp_memory_add",
    "spark_nlp_memory_search",
    "spark_nlp_get_info",
]

if _SPARK_NLP_AVAILABLE:
    _logger.info("Spark NLP integration loaded")
else:
    _logger.debug("Spark NLP not available - no-op bridge")
