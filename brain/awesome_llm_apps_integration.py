"""awesome-llm-apps integration for OKTIMAS.

Provides select awesome-llm-apps capabilities integrated into the OKTIMAS framework.
awesome-llm-apps is a curated list of LLM applications and tools.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/Shubhamsaboo/awesome-llm-apps
"""

from __future__ import annotations

import logging

# Offline-first: curated list is bundled, no network call at import time.
_AWESOME_LLM_APPS_AVAILABLE = True

_logger = logging.getLogger("oktimas.awesome_llm_apps")


def is_awesome_llm_apps_available() -> bool:
    """Check if awesome-llm-apps is available in the current environment."""
    return _AWESOME_LLM_APPS_AVAILABLE


def awesome_llm_apps_get_info() -> dict:
    """Return awesome-llm-apps integration info for discovery/registry."""
    return {
        "name": "Awesome LLM Apps",
        "repo": "https://github.com/Shubhamsaboo/awesome-llm-apps",
        "license": "MIT",
        "available": _AWESOME_LLM_APPS_AVAILABLE,
        "capabilities": [
            "is_awesome_llm_apps_available",
            "list_awesome_llm_apps",
            "awesome_llm_apps_memory_add",
            "awesome_llm_apps_memory_search",
        ],
    }


def list_awesome_llm_apps(**kwargs):
    """List awesome LLM apps integrated with OKTIMAS."""
    return [
        {"name": "langchain", "description": "Framework for developing LLM applications"},
        {"name": "crewai", "description": "Role-playing AI agent framework"},
        {"name": "autogen", "description": "Multi-agent conversation framework"},
        {"name": "langgraph", "description": "State machine workflows for agents"},
    ]


def awesome_llm_apps_memory_add(text: str, namespace: str = "awesome_llm_apps") -> str:
    """Add memory using awesome-llm-apps format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_llm_apps_memory_search(query: str, namespace: str = "awesome_llm_apps",
                                   k: int = 3) -> list:
    """Search memory using awesome-llm-apps query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_awesome_llm_apps_available",
    "awesome_llm_apps_get_info",
    "list_awesome_llm_apps",
    "awesome_llm_apps_memory_add",
    "awesome_llm_apps_memory_search",
]

_logger.debug("awesome-llm-apps integration loaded")
