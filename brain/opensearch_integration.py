"""OpenSearch integration for OKTIMAS.

OpenSearch (Apache-2.0) [B248] — optional Python package bridge with OKTIMAS memory.
https://github.com/opensearch-project/opensearch

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENSEARCH_AVAILABLE = False
_OPENSEARCH_IMPORT_ERROR = None
try:
    import opensearchpy  # type: ignore
    _OPENSEARCH_AVAILABLE = True
    _OPENSEARCH_IMPORT_ERROR = None
except Exception as exc:
    _OPENSEARCH_AVAILABLE = False
    _OPENSEARCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.opensearch")
_ENV_REQUIRED = ('OPENSEARCH_URL',)


def is_opensearch_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENSEARCH_AVAILABLE


def opensearch_memory_add(text: str, namespace: str = "opensearch") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSearch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensearch_memory_search(query: str, namespace: str = "opensearch", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSearch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensearch_get_info() -> dict:
    """Return OpenSearch integration info for discovery/registry."""
    info = {
        "name": "OpenSearch",
        "repo": "https://github.com/opensearch-project/opensearch",
        "license": "Apache-2.0",
        "package": "opensearch-py",
        "available": _OPENSEARCH_AVAILABLE,
        "load_error": _OPENSEARCH_IMPORT_ERROR,
        "capabilities": [
            "is_opensearch_available",
            "opensearch_memory_add",
            "opensearch_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_opensearch_available",
    "opensearch_memory_add",
    "opensearch_memory_search",
    "opensearch_get_info",
]

if _OPENSEARCH_AVAILABLE:
    _logger.info("OpenSearch integration loaded")
else:
    _logger.debug("OpenSearch not available - no-op bridge")
