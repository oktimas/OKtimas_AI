"""Apache Cassandra integration for OKTIMAS.

Apache Cassandra (Apache-2.0) [B287] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/cassandra

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CASSANDRA_AVAILABLE = False
_CASSANDRA_IMPORT_ERROR = None
try:
    import cassandra  # type: ignore
    _CASSANDRA_AVAILABLE = True
    _CASSANDRA_IMPORT_ERROR = None
except Exception as exc:
    _CASSANDRA_AVAILABLE = False
    _CASSANDRA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cassandra")
_ENV_REQUIRED = ('CASSANDRA_HOSTS',)


def is_cassandra_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CASSANDRA_AVAILABLE


def cassandra_memory_add(text: str, namespace: str = "cassandra") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Cassandra namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cassandra_memory_search(query: str, namespace: str = "cassandra", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Cassandra notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cassandra_get_info() -> dict:
    """Return Apache Cassandra integration info for discovery/registry."""
    info = {
        "name": "Apache Cassandra",
        "repo": "https://github.com/apache/cassandra",
        "license": "Apache-2.0",
        "package": "cassandra-driver",
        "available": _CASSANDRA_AVAILABLE,
        "load_error": _CASSANDRA_IMPORT_ERROR,
        "capabilities": [
            "is_cassandra_available",
            "cassandra_memory_add",
            "cassandra_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cassandra_available",
    "cassandra_memory_add",
    "cassandra_memory_search",
    "cassandra_get_info",
]

if _CASSANDRA_AVAILABLE:
    _logger.info("Apache Cassandra integration loaded")
else:
    _logger.debug("Apache Cassandra not available - no-op bridge")
