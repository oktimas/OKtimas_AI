"""CAMEL integration for OKTIMAS.

Provides select CAMEL capabilities integrated into the OKTIMAS framework.
CAMEL is a framework for analyzing the effects of agent communication patterns.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import os
import warnings

# CAMEL integration - only load if available
_CAMEL_AVAILABLE = False

try:
    import camel
    _CAMEL_AVAILABLE = True
except Exception:
    _CAMEL_AVAILABLE = False


def is_camel_available() -> bool:
    """Check if CAMEL is available in the current environment."""
    return _CAMEL_AVAILABLE


def create_agent_simulation(agent1_role, agent2_role, task, **kwargs):
    """Create a CAMEL agent simulation integrated with OKTIMAS."""
    if not _CAMEL_AVAILABLE:
        return None
    
    try:
        from camel.agents import ChatAgent
        from camel.topic import Topic
        
        agent1 = ChatAgent(role=agent1_role)
        agent2 = ChatAgent(role=agent2_role)
        
        topic = Topic(task)
        
        return {
            "agent1": agent1,
            "agent2": agent2,
            "topic": topic,
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.camel")
        _logger.error(f"Error creating CAMEL agent simulation: {e}")
        return None


def camel_memory_add(text: str, namespace: str = "camel") -> str:
    """Add memory using CAMEL format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camel_memory_search(query: str, namespace: str = "camel", k: int = 3) -> list:
    """Search memory using CAMEL query format, using OKTIMAS memory layer."""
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
    "is_camel_available",
    "create_agent_simulation",
    "camel_memory_add",
    "camel_memory_search",
]

# Log integration status
if _CAMEL_AVAILABLE:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.camel")
    _logger.info("CAMEL integration loaded successfully")
else:
    import logging as _log_mod
    _logger = _log_mod.getLogger("oktimas.camel")
    _logger.debug("CAMEL not available - integration will be no-op")


def camel_get_info() -> dict:
    """Return camel integration info for discovery/registry."""
    return {
        "name": "Camel",
        "url": "https://github.com/camel-ai/camel",
        "available": is_camel_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("camel_") and callable(globals()[n])
        ),
    }
