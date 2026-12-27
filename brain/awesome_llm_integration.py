"""
Awesome LLM integration for OKTIMAS.

Provides curated Awesome-LLM resource lists integrated into the OKTIMAS framework.
Awesome-LLM is a curated list of LLM resources, tools, and projects.
This integration makes the curated resources available to OKTIMAS.

License: MIT (compatible with OKTIMAS - original repo is MIT)
Original: https://github.com/Hannibal046/Awesome-LLM
"""

from __future__ import annotations

import json
import logging
import os
from typing import List

# Awesome LLM integration - always available (local resource list)
_AWESOME_LLM_AVAILABLE = True

# Default path to resources file
_RESOURCES_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..",
    "awesome_llm_resources.json"
)

# Try to load the local resources file
_RESOURCES = {}
if os.path.exists(_RESOURCES_FILE):
    try:
        with open(_RESOURCES_FILE, "r", encoding="utf-8") as f:
            _RESOURCES = json.load(f)
    except Exception:
        _RESOURCES = {}

_logger = logging.getLogger("oktimas.awesome_llm")


def is_awesome_llm_available() -> bool:
    """Check if Awesome LLM resources are available."""
    return _AWESOME_LLM_AVAILABLE


def awesome_llm_get_info() -> dict:
    """Return Awesome LLM integration info for discovery/registry."""
    return {
        "name": "Awesome LLM",
        "repo": "https://github.com/Hannibal046/Awesome-LLM",
        "license": "MIT",
        "available": _AWESOME_LLM_AVAILABLE,
        "capabilities": [
            "is_awesome_llm_available",
            "awesome_llm_get_resources",
            "awesome_llm_search",
        ],
    }


def awesome_llm_get_resources(category: str = "") -> dict:
    """Get resources from the Awesome LLM list.

    Args:
        category: Optional category filter (e.g., "frameworks", "tools").

    Returns:
        Resources dictionary.
    """
    if category and category in _RESOURCES:
        return {"category": category, "resources": _RESOURCES[category]}
    return {"all_available": True, "categories": list(_RESOURCES.keys()),
            "total_categories": len(_RESOURCES)}


def awesome_llm_search(keyword: str) -> List[str]:
    """Search resources by keyword.

    Args:
        keyword: Search keyword.

    Returns:
        List of matching resource names.
    """
    results = []
    for category, resources in _RESOURCES.items():
        for resource in resources:
            if keyword.lower() in resource.lower():
                results.append(f"{category}: {resource}")
    return results[:50] if len(results) > 50 else results


# Generate resources file if not exists (at module level, best effort)
def _initialize_resources_file():
    """Create the resources file if it doesn't exist."""
    global _RESOURCES
    if os.path.exists(_RESOURCES_FILE):
        return
    try:
        os.makedirs(os.path.dirname(_RESOURCES_FILE), exist_ok=True)
        default_resources = {
            "frameworks": [
                "LangChain", "LangGraph", "CrewAI", "AutoGen",
                "OpenAI Agents SDK", "smolagents", "Dify"
            ],
            "tools": [
                "LangSmith", "DSPy", "RAGAS", "Mem0", "Langfuse"
            ],
            "infrastructure": [
                "Qdrant", "Chroma", "Milvus", "Ollama", "vLLM"
            ],
            "evaluation": [
                "Promptfoo", "Guardrails AI", "NeMo Guardrails"
            ],
            "agents": [
                "AutoGPT", "BabyAGI", "AgentGPT", "MetaGPT"
            ]
        }
        with open(_RESOURCES_FILE, "w", encoding="utf-8") as f:
            json.dump(default_resources, f, ensure_ascii=False, indent=2)
        _RESOURCES = default_resources
    except Exception as _e:
        _logger.debug(f"Could not initialize resources file: {_e}")


# Initialize at import time
_initialize_resources_file()

# Export key symbols for easy importing
__all__ = [
    "is_awesome_llm_available",
    "awesome_llm_get_info",
    "awesome_llm_get_resources",
    "awesome_llm_search",
]

# Log integration status
_logger.info("Awesome LLM integration loaded successfully")