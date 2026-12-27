"""awesome-agents integration for OKTIMAS.

Provides select awesome-agents capabilities integrated into the OKTIMAS framework.
awesome-agents (kyrolabs) is a curated index of agent frameworks, tools and apps.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# awesome-agents integration - index repo, always usable
_AWESOME_AGENTS_AVAILABLE = True

_logger = logging.getLogger("oktimas.awesome_agents")

# Curated top-level resource map (source: kyrolabs/awesome-agents)
_RESOURCES = {
    "frameworks": [
        "LangGraph", "LangChain", "CrewAI", "AutoGen", "Semantic Kernel",
        "OpenAI Agents SDK", "Google ADK", "Pydantic AI", "LlamaIndex",
        "Haystack", "smolagents", "Agno", "DSPy", "CAMEL",
    ],
    "autonomous_agents": [
        "AutoGPT", "BabyAGI", "MetaGPT", "OpenHands", "SWE-agent",
        "AgentGPT", "Agent Zero", "SuperAGI",
    ],
    "coding_agents": [
        "Aider", "Cline", "Continue", "Open Interpreter", "SWE-agent",
    ],
    "browser_agents": [
        "Browser Use", "Stagehand", "Playwright MCP", "Skyvern",
    ],
    "memory_and_vectors": [
        "Mem0", "Letta", "Chroma", "Qdrant", "Milvus", "Weaviate", "pgvector",
    ],
    "observability": [
        "Langfuse", "Arize Phoenix", "AgentOps", "Opik", "promptfoo",
    ],
    "protocols": ["MCP", "A2A"],
    "workflow": ["n8n", "Dify", "Flowise", "Langflow", "Temporal"],
}


def is_awesome_agents_available() -> bool:
    """Check if awesome-agents index is usable."""
    return _AWESOME_AGENTS_AVAILABLE


def awesome_agents_get_info() -> dict:
    """Return awesome-agents integration info."""
    return {
        "name": "awesome-agents",
        "url": "https://github.com/kyrolabs/awesome-agents",
        "license": "MIT",
        "available": _AWESOME_AGENTS_AVAILABLE,
        "categories": sorted(_RESOURCES),
        "total_resources": sum(len(v) for v in _RESOURCES.values()),
        "functions": [
            "is_awesome_agents_available",
            "awesome_agents_get_categories",
            "awesome_agents_list",
            "awesome_agents_search",
            "awesome_agents_get_info",
        ],
    }


def awesome_agents_get_categories() -> dict:
    """Return the curated category -> resource mapping."""
    return {k: list(v) for k, v in _RESOURCES.items()}


def awesome_agents_list(category: str = "") -> list:
    """List resources, optionally filtered by category."""
    if category:
        return list(_RESOURCES.get(category.strip().lower(), []))
    out = []
    for items in _RESOURCES.values():
        out.extend(items)
    return out


def awesome_agents_search(query: str = "") -> list:
    """Search curated resources by name (case-insensitive substring)."""
    q = (query or "").strip().lower()
    if not q:
        return awesome_agents_list()
    hits = []
    for category, items in _RESOURCES.items():
        for item in items:
            if q in item.lower():
                hits.append({"name": item, "category": category})
    return hits


__all__ = [
    "is_awesome_agents_available",
    "awesome_agents_get_info",
    "awesome_agents_get_categories",
    "awesome_agents_list",
    "awesome_agents_search",
]

_logger.debug("awesome-agents index loaded (%d resources)", len(awesome_agents_list()))