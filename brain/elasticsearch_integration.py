"""Elasticsearch integration for OKTIMAS.

Elasticsearch (Elastic-2.0) [B247] — optional Python package bridge with OKTIMAS memory.
https://github.com/elastic/elasticsearch

License: Elastic-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ELASTICSEARCH_AVAILABLE = False
_ELASTICSEARCH_IMPORT_ERROR = None
try:
    import elasticsearch  # type: ignore
    _ELASTICSEARCH_AVAILABLE = True
    _ELASTICSEARCH_IMPORT_ERROR = None
except Exception as exc:
    _ELASTICSEARCH_AVAILABLE = False
    _ELASTICSEARCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.elasticsearch")
_ENV_REQUIRED = ('ELASTICSEARCH_URL',)


def is_elasticsearch_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ELASTICSEARCH_AVAILABLE


def elasticsearch_memory_add(text: str, namespace: str = "elasticsearch") -> str:
    """Store a note in the OKTIMAS memory layer under the Elasticsearch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elasticsearch_memory_search(query: str, namespace: str = "elasticsearch", k: int = 3) -> list:
    """Search OKTIMAS memory for Elasticsearch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elasticsearch_get_info() -> dict:
    """Return Elasticsearch integration info for discovery/registry."""
    info = {
        "name": "Elasticsearch",
        "repo": "https://github.com/elastic/elasticsearch",
        "license": "Elastic-2.0",
        "package": "elasticsearch",
        "available": _ELASTICSEARCH_AVAILABLE,
        "load_error": _ELASTICSEARCH_IMPORT_ERROR,
        "capabilities": [
            "is_elasticsearch_available",
            "elasticsearch_memory_add",
            "elasticsearch_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_elasticsearch_available",
    "elasticsearch_memory_add",
    "elasticsearch_memory_search",
    "elasticsearch_get_info",
]

if _ELASTICSEARCH_AVAILABLE:
    _logger.info("Elasticsearch integration loaded")
else:
    _logger.debug("Elasticsearch not available - no-op bridge")
