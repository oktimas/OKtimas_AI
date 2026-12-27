"""Google ADK integration for OKTIMAS.

Provides select Google ADK (Agent Development Kit) capabilities integrated into the OKTIMAS framework.
Google ADK is Google's framework for building AI agents.

License: Apache 2.0 (compatible with OKTIMAS - permissive license)
"""

from __future__ import annotations

import os
import warnings

# Google ADK integration - only load if available
_GOOGLE_ADK_AVAILABLE = False

try:
    import google.adk
    _GOOGLE_ADK_AVAILABLE = True
except Exception:
    _GOOGLE_ADK_AVAILABLE = False


def is_google_adk_available() -> bool:
    """Check if Google ADK is available in the current environment."""
    return _GOOGLE_ADK_AVAILABLE


def create_agent_app(agent_name, **kwargs):
    """Create a Google ADK agent app integrated with OKTIMAS."""
    if not _GOOGLE_ADK_AVAILABLE:
        return None
    
    try:
        from google.adk.agents import Agent
        from google.adk.runners import InProcessRunner
        
        agent = Agent(
            name=agent_name,
            **kwargs
        )
        
        runner = InProcessRunner(agent=agent)
        
        return {"agent": agent, "runner": runner}
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.google_adk")
        _logger.error(f"Error creating Google ADK agent: {e}")
        return None


def google_adk_memory_add(text: str, namespace: str = "google_adk") -> str:
    """Add memory using Google ADK format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_adk_memory_search(query: str, namespace: str = "google_adk", k: int = 3) -> list:
    """Search memory using Google ADK query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def google_adk_get_info() -> dict:
    """Return Google ADK integration info for discovery/registry."""
    return {
        "name": "Google ADK",
        "repo": "https://github.com/google/adk-python",
        "license": "Apache-2.0",
        "available": _GOOGLE_ADK_AVAILABLE,
        "capabilities": [
            "is_google_adk_available",
            "create_agent_app",
            "google_adk_memory_add",
            "google_adk_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_google_adk_available",
    "google_adk_get_info",
    "create_agent_app",
    "google_adk_memory_add",
    "google_adk_memory_search",
]

# Log integration status
import logging as _log_mod
_logger = _log_mod.getLogger("oktimas.google_adk")
if _GOOGLE_ADK_AVAILABLE:
    _logger.info("Google ADK integration loaded successfully")
else:
    _logger.debug("Google ADK not available - integration will be no-op")