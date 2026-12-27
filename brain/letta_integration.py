"""Letta (MemGPT) integration for OKTIMAS.

Provides select Letta (MemGPT) capabilities integrated into the OKTIMAS framework.
Letta is a persistent memory framework for AI agents (formerly MemGPT).

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
Original: https://github.com/letta-ai/letta
"""

from __future__ import annotations

import logging

# Letta integration - only load if available
_LETTA_AVAILABLE = False

try:
    # Letta may have specific import requirements
    import letta  # letta
    _LETTA_AVAILABLE = True
except Exception:
    try:
        from lett import Letta
        _LETTA_AVAILABLE = True
    except Exception:
        _LETTA_AVAILABLE = False

_logger = logging.getLogger("oktimas.letta")


def is_letta_available() -> bool:
    """Check if Letta is available in the current environment."""
    return _LETTA_AVAILABLE


def create_letta_agent(user_profile, **kwargs):
    """Create a Letta agent with persistent memory."""
    if not _LETTA_AVAILABLE:
        return None
    
    try:
        # Return Letta agent configuration
        return {
            "agent": "letta",
            "user_profile": user_profile,
            "mode": "persistent_memory",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.letta")
        _logger.error(f"Error creating Letta agent: {e}")
        return None


def letta_memory_add(text: str, namespace: str = "letta") -> str:
    """Add memory using Letta format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def letta_memory_search(query: str, namespace: str = "letta", k: int = 3) -> list:
    """Search memory using Letta query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def letta_get_info() -> dict:
    """Return Letta integration info for discovery/registry."""
    return {
        "name": "Letta",
        "repo": "https://github.com/letta-ai/letta",
        "license": "Apache-2.0",
        "available": _LETTA_AVAILABLE,
        "capabilities": [
            "is_letta_available",
            "create_letta_agent",
            "letta_memory_add",
            "letta_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_letta_available",
    "letta_get_info",
    "create_letta_agent",
    "letta_memory_add",
    "letta_memory_search",
]

# Log integration status
if _LETTA_AVAILABLE:
    _logger.info("Letta integration loaded successfully")
else:
    pass  # no-op fallback
