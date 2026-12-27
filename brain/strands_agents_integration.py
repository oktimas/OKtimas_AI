"""
Strands Agents integration for OKTIMAS.

Provides select AWS Strands Agents capabilities integrated into the OKTIMAS
framework. Strands Agents is an open-source SDK for building multi-agent
systems with AWS Bedrock.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
Original: https://github.com/aws-samples/sample-getting-started-with-strands-agents-course
"""

from __future__ import annotations

import logging

# Strands Agents integration - only load if available
_STRANDS_AVAILABLE = False

try:
    import strands  # strands-agents
    _STRANDS_AVAILABLE = True
except Exception:
    strands = None

_logger = logging.getLogger("oktimas.strands")


def is_strands_available() -> bool:
    """Check if Strands Agents is available in the current environment."""
    return _STRANDS_AVAILABLE


def strands_get_info() -> dict:
    """Return Strands Agents integration info for discovery/registry."""
    return {
        "name": "Strands Agents",
        "repo": "https://github.com/aws-samples/sample-getting-started-with-strands-agents-course",
        "license": "Apache-2.0",
        "available": _STRANDS_AVAILABLE,
        "capabilities": [
            "is_strands_available",
            "strands_memory_add",
            "strands_memory_search",
        ],
    }


def strands_memory_add(text: str, namespace: str = "strands") -> str:
    """Add memory using Strands Agents format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def strands_memory_search(query: str, namespace: str = "strands", k: int = 3) -> list:
    """Search memory using Strands Agents query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# Export key symbols for easy importing
__all__ = [
    "is_strands_available",
    "strands_get_info",
    "strands_memory_add",
    "strands_memory_search",
]

# Log integration status
if _STRANDS_AVAILABLE:
    _logger.info("Strands Agents integration loaded successfully")
else:
    _logger.debug("Strands Agents not available - integration will be no-op")


def is_strands_agents_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_STRANDS_AVAILABLE", False))


def strands_agents_get_info() -> dict:
    """Return strands_agents integration info for discovery/registry."""
    return {
        "name": "Strands Agents",
        "url": "",
        "available": is_strands_agents_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("strands_agents_") and callable(globals()[n])
        ),
    }
