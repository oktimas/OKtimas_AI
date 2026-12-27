"""Awesome AI Agents integration for OKTIMAS.

Provides select Awesome AI Agents capabilities integrated into the OKTIMAS framework.
Awesome AI Agents is a curated list of AI agent frameworks and tools.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/e2b-dev/awesome-ai-agents
"""

from __future__ import annotations

import logging

# Offline-first: curated list is bundled, no network call at import time.
_AWESOME_AI_AGENTS_AVAILABLE = True

_logger = logging.getLogger("oktimas.awesome_ai_agents")


def is_awesome_ai_agents_available() -> bool:
    """Check if Awesome AI Agents is available in the current environment."""
    return _AWESOME_AI_AGENTS_AVAILABLE


def awesome_ai_agents_get_info() -> dict:
    """Return Awesome AI Agents integration info for discovery/registry."""
    return {
        "name": "Awesome AI Agents",
        "repo": "https://github.com/e2b-dev/awesome-ai-agents",
        "license": "MIT",
        "available": _AWESOME_AI_AGENTS_AVAILABLE,
        "capabilities": [
            "is_awesome_ai_agents_available",
            "list_ai_agents",
            "awesome_ai_agents_memory_add",
            "awesome_ai_agents_memory_search",
        ],
    }


def list_ai_agents(**kwargs):
    """List awesome AI agents integrated with OKTIMAS."""
    return [
        {"name": "autogen", "description": "Microsoft AutoGen"},
        {"name": "langgraph", "description": "LangChain's stateful framework"},
        {"name": "crewai", "description": "CrewAI role-playing agents"},
        {"name": "autogpt", "description": "Autonomous GPT-4 experiment"},
        {"name": "babyagi", "description": "Task-driven autonomous agent"},
    ]


def awesome_ai_agents_memory_add(text: str, namespace: str = "awesome_ai_agents") -> str:
    """Add memory using Awesome AI Agents format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_ai_agents_memory_search(query: str, namespace: str = "awesome_ai_agents",
                                    k: int = 3) -> list:
    """Search memory using Awesome AI Agents query format, using OKTIMAS memory layer."""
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
    "is_awesome_ai_agents_available",
    "awesome_ai_agents_get_info",
    "list_ai_agents",
    "awesome_ai_agents_memory_add",
    "awesome_ai_agents_memory_search",
]

_logger.debug("Awesome AI Agents integration loaded")
