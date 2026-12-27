"""SWE-agent integration for OKTIMAS.

Provides select SWE-agent capabilities integrated into the OKTIMAS framework.
SWE-agent is a framework for software engineering tasks with LLMs.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# SWE-agent integration - only load if available
_SWE_AGENT_AVAILABLE = False

try:
    import sweagent  # swe-agent
    _SWE_AGENT_AVAILABLE = True
except Exception:
    _SWE_AGENT_AVAILABLE = False

_logger = logging.getLogger("oktimas.swe_agent")


def is_swe_agent_available() -> bool:
    """Check if SWE-agent is available in the current environment."""
    return _SWE_AGENT_AVAILABLE


def solve_issue(issue_number, repo, **kwargs):
    """Attempt to solve a software engineering issue using SWE-agent."""
    if not _SWE_AGENT_AVAILABLE:
        return None
    
    try:
        # Return SWE-agent configuration for issue solving
        return {
            "issue_number": issue_number,
            "repository": repo,
            "mode": "automated",
            "config": kwargs,
            "status": "integration_loaded",
        }
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.swe_agent")
        _logger.error(f"Error setting up SWE-agent: {e}")
        return None


def swe_agent_memory_add(text: str, namespace: str = "swe_agent") -> str:
    """Add memory using SWE-agent format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swe_agent_memory_search(query: str, namespace: str = "swe_agent", k: int = 3) -> list:
    """Search memory using SWE-agent query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def swe_agent_get_info() -> dict:
    """Return SWE-agent integration info for discovery/registry."""
    return {
        "name": "SWE-agent",
        "repo": "https://github.com/SWE-agent/SWE-agent",
        "license": "MIT",
        "available": _SWE_AGENT_AVAILABLE,
        "capabilities": [
            "is_swe_agent_available",
            "solve_issue",
            "swe_agent_memory_add",
            "swe_agent_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_swe_agent_available",
    "swe_agent_get_info",
    "solve_issue",
    "swe_agent_memory_add",
    "swe_agent_memory_search",
]

# Log integration status
if _SWE_AGENT_AVAILABLE:
    _logger.info("SWE-agent integration loaded successfully")
else:
    _logger.debug("SWE-agent not available - integration will be no-op")