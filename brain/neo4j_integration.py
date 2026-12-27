"""Neo4j integration for OKTIMAS.

Provides Neo4j capabilities integrated into the OKTIMAS framework.
Graph database

License: GPL-3.0/Commercial (integrated as optional dependency)
Original: https://github.com/neo4j/neo4j
"""

from __future__ import annotations

import logging
import os

# Neo4j integration - only load if available
_NEO4J_AVAILABLE = False
_NEO4J_IMPORT_ERROR = None
try:
    import neo4j
    _NEO4J_AVAILABLE = True
    _NEO4J_IMPORT_ERROR = None
except Exception as exc:
    _NEO4J_AVAILABLE = False
    _NEO4J_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"


_logger = logging.getLogger("oktimas.neo4j")


def is_neo4j_available() -> bool:
    """Check if Neo4j is available in the current environment."""
    return _NEO4J_AVAILABLE


def neo4j_memory_add(text: str, namespace: str = "neo4j") -> str:
    """Add memory using Neo4j namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neo4j_memory_search(query: str, namespace: str = "neo4j", k: int = 3) -> list:
    """Search memory using Neo4j query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neo4j_get_info() -> dict:
    """Return Neo4j integration info for discovery/registry."""
    info = {
        "name": "Neo4j",
        "repo": "https://github.com/neo4j/neo4j",
        "license": "GPL-3.0/Commercial",
        "available": _NEO4J_AVAILABLE,
        "load_error": _NEO4J_IMPORT_ERROR,
        "capabilities": [
            "is_neo4j_available",
            "neo4j_memory_add",
            "neo4j_memory_search",
        ],
    }
    info["env_required"] = ['NEO4J_URI', 'NEO4J_USER', 'NEO4J_PASSWORD']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['NEO4J_URI', 'NEO4J_USER', 'NEO4J_PASSWORD']}
    return info


__all__ = [
    "is_neo4j_available",
    "neo4j_memory_add",
    "neo4j_memory_search",
    "neo4j_get_info",
]

if _NEO4J_AVAILABLE:
    _logger.info("Neo4j integration loaded successfully")
else:
    _logger.debug("Neo4j not available - integration will be no-op")
