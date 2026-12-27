"""GenAI Agents (NirDiamant) integration for OKTIMAS.

Provides access to NirDiamant's collection of GenAI agent implementations and patterns.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/NirDiamant/GenAI_Agents
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

_logger = logging.getLogger("oktimas.genai_agents")

def is_genai_agents_available() -> bool:
    """Check if GenAI Agents integration is available."""
    return True  # Always available - uses built-in data

# Default data path
_GENAI_AGENTS_PATH = Path(__file__).parent.parent / "data" / "genai_agents.json"

# Built-in fallback agent patterns
_BUILTIN_AGENTS = [
    {
        "name": "Basic Agent",
        "pattern": "react",
        "description": "Simple ReAct (Reasoning + Acting) agent pattern",
        "use_cases": ["general purpose", "tool use", "multi-step reasoning"],
        "complexity": "beginner",
    },
    {
        "name": "Planning Agent",
        "pattern": "plan-and-execute",
        "description": "Agent that plans before executing, breaking tasks into steps",
        "use_cases": ["complex tasks", "multi-step workflows", "strategic reasoning"],
        "complexity": "intermediate",
    },
    {
        "name": "Reflexion Agent",
        "pattern": "reflexion",
        "description": "Agent that reflects on past actions to improve future performance",
        "use_cases": ["learning from mistakes", "iterative improvement", "self-correction"],
        "complexity": "advanced",
    },
    {
        "name": "Multi-Agent Collaboration",
        "pattern": "multi-agent",
        "description": "Multiple agents working together with different roles",
        "use_cases": ["complex problem solving", "specialized roles", "parallel processing"],
        "complexity": "advanced",
    },
    {
        "name": "RAG Agent",
        "pattern": "rag",
        "description": "Agent with retrieval-augmented generation capabilities",
        "use_cases": ["knowledge-intensive tasks", "document QA", "fact-seeking"],
        "complexity": "intermediate",
    },
    {
        "name": "Code Agent",
        "pattern": "code-generation",
        "description": "Agent specialized for code generation and debugging",
        "use_cases": ["software development", "debugging", "refactoring"],
        "complexity": "intermediate",
    },
    {
        "name": "Research Agent",
        "pattern": "research",
        "description": "Agent that performs deep research with web search and synthesis",
        "use_cases": ["market research", "academic research", "competitive analysis"],
        "complexity": "advanced",
    },
    {
        "name": "Self-Consistency Agent",
        "pattern": "self-consistency",
        "description": "Agent that generates multiple reasoning paths and selects consensus",
        "use_cases": ["high-stakes decisions", "verification", "reducing hallucination"],
        "complexity": "advanced",
    },
]


_GENAI_AGENTS_CACHE: list[dict[str, Any]] | None = None


def _load_agents() -> list[dict[str, Any]]:
    """Load agents from file or return built-in fallback."""
    if _GENAI_AGENTS_PATH.exists():
        try:
            with open(_GENAI_AGENTS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception as e:
            _logger.warning(f"Failed to load agents from {_GENAI_AGENTS_PATH}: {e}")
    return _BUILTIN_AGENTS


def get_agents(refresh: bool = False) -> list[dict[str, Any]]:
    """Get all GenAI agent patterns."""
    global _GENAI_AGENTS_CACHE
    if _GENAI_AGENTS_CACHE is None or refresh:
        _GENAI_AGENTS_CACHE = _load_agents()
    return _GENAI_AGENTS_CACHE


def search_agents(query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Search agents by keyword in name, pattern, or description."""
    query_lower = query.lower()
    results = []
    for a in get_agents():
        if (query_lower in a.get("name", "").lower() 
            or query_lower in a.get("pattern", "").lower()
            or query_lower in a.get("description", "").lower()):
            results.append(a)
            if len(results) >= limit:
                break
    return results


def get_agents_by_pattern(pattern: str) -> list[dict[str, Any]]:
    """Get agents filtered by pattern type."""
    pattern_lower = pattern.lower()
    return [
        a for a in get_agents() 
        if a.get("pattern", "").lower() == pattern_lower
    ]


def list_patterns() -> list[str]:
    """List unique agent patterns."""
    patterns = [a.get("pattern", "") for a in get_agents() if a.get("pattern")]
    return sorted(set(patterns))


def list_complexities() -> list[str]:
    """List unique complexity levels."""
    complexities = [a.get("complexity", "") for a in get_agents() if a.get("complexity")]
    return sorted(set(complexities))


def genai_agents_get_info() -> dict[str, Any]:
    """Return integration info for discovery/registry."""
    return {
        "name": "GenAI Agents (NirDiamant)",
        "repo": "https://github.com/NirDiamant/GenAI_Agents",
        "license": "MIT",
        "available": True,
        "capabilities": [
            "get_agents",
            "search_agents",
            "get_agents_by_pattern",
            "list_patterns",
            "list_complexities",
        ],
        "agent_count": len(get_agents()),
    }

def genai_agents_memory_add(text: str, namespace: str = "genai_agents") -> str:
    """Add text to OKTIMAS memory layer under genai_agents namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_add(text, ns=namespace)
    except Exception as e:
        _logger.error(f"Failed to add memory: {e}")
        return f"Error: {e}"


def genai_agents_memory_search(query: str, namespace: str = "genai_agents", k: int = 3) -> list:
    """Search OKTIMAS memory layer for genai_agents namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_search(query, ns=namespace, k=k)
    except Exception as e:
        _logger.error(f"Failed to search memory: {e}")
        return []


__all__ = [
    "is_genai_agents_available",
    "get_agents",
    "search_agents",
    "get_agents_by_pattern",
    "list_patterns",
    "list_complexities",
    "genai_agents_get_info",
    "genai_agents_memory_add",
    "genai_agents_memory_search",
]

_logger.info("GenAI Agents integration loaded successfully")