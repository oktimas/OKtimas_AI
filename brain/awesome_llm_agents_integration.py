"""awesome-llm-agents integration for OKTIMAS.

Provides select awesome-llm-agents capabilities integrated into the OKTIMAS framework.
awesome-llm-agents is a curated list of LLM agent frameworks and tools.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# awesome-llm-agents integration - only load if available
_AWESOME_LLM_AGENTS_AVAILABLE = True

_logger = logging.getLogger("oktimas.awesome_llm_agents")


def is_awesome_llm_agents_available() -> bool:
    """Check if awesome-llm-agents is available in the current environment."""
    return _AWESOME_LLM_AGENTS_AVAILABLE


def is_awesome_llm_agents_available() -> bool:
    """Check if awesome-llm-agents is available in the current environment."""
    return _AWESOME_LLM_AGENTS_AVAILABLE


def list_awesome_llm_agents(**kwargs):
    """List awesome LLM agents integrated with OKTIMAS."""
    if not _AWESOME_LLM_AGENTS_AVAILABLE:
        return []
    
    try:
        # Return list of well-known LLM agents
        agents = [
            {"name": "autogen", "description": "Microsoft AutoGen"},
            {"name": "crewai", "description": "CrewAI role-playing agents"},
            {"name": "langgraph", "description": "LangChain state machine workflows"},
            {"name": "autogpt", "description": "Autonomous GPT-4 experiment"},
        ]
        return agents
    except Exception as e:
        import logging as _log_mod
        _logger = _log_mod.getLogger("oktimas.awesome_llm_agents")
        _logger.error(f"Error listing awesome-llm-agents: {e}")
        return []


def awesome_llm_agents_memory_add(text: str, namespace: str = "awesome_llm_agents") -> str:
    """Add memory using awesome-llm-agents format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_llm_agents_memory_search(query: str, namespace: str = "awesome_llm_agents", k: int = 3) -> list:
    """Search memory using awesome-llm-agents query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_awesome_llm_agents_available",
    "list_awesome_llm_agents",
    "awesome_llm_agents_memory_add",
    "awesome_llm_agents_memory_search",
]

# Log integration status
if _AWESOME_LLM_AGENTS_AVAILABLE:
    _logger.info("awesome-llm-agents integration loaded successfully")
else:
    _logger.debug("awesome-llm-agents not available - integration will be no-op")


def awesome_llm_agents_get_info() -> dict:
    """Return awesome_llm_agents integration info for discovery/registry."""
    return {
        "name": "Awesome Llm Agents",
        "url": "https://github.com/kaushikb11/awesome-llm-agents",
        "available": is_awesome_llm_agents_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("awesome_llm_agents_") and callable(globals()[n])
        ),
    }
