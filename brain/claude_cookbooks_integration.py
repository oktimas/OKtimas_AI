"""Claude Cookbooks integration for OKTIMAS.

Provides access to Anthropic's official cookbooks for prompt engineering,
best practices, and example implementations.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/anthropics/claude-cookbook
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

_logger = logging.getLogger("oktimas.claude_cookbooks")

def is_claude_cookbooks_available() -> bool:
    """Check if Claude Cookbooks integration is available."""
    return True  # Always available - uses built-in data

# Default cookbooks data path
_COOKBOOKS_PATH = Path(__file__).parent.parent / "data" / "claude_cookbooks.json"

# Built-in fallback cookbook entries
_BUILTIN_COOKBOOKS = [
    {
        "title": "Prompt Engineering Basics",
        "category": "prompt-engineering",
        "description": "Fundamental techniques for effective prompting with Claude",
        "url": "https://github.com/anthropics/claude-cookbook/blob/main/prompt_engineering/basic_prompting.ipynb",
    },
    {
        "title": "Chain of Thought Prompting",
        "category": "prompt-engineering",
        "description": "Using chain-of-thought reasoning for complex tasks",
        "url": "https://github.com/anthropics/claude-cookbook/blob/main/prompt_engineering/chain_of_thought.ipynb",
    },
    {
        "title": "Structured Output with XML Tags",
        "category": "output-formatting",
        "description": "Getting structured output using XML tags",
        "url": "https://github.com/anthropics/claude-cookbook/blob/main/output_formatting/xml_tags.ipynb",
    },
    {
        "title": "Tool Use with Claude",
        "category": "tool-use",
        "description": "How to implement tool use and function calling with Claude",
        "url": "https://github.com/anthropics/claude-cookbook/blob/main/tool_use/basic_tool_use.ipynb",
    },
    {
        "title": "RAG with Claude",
        "category": "rag",
        "description": "Building retrieval-augmented generation systems with Claude",
        "url": "https://github.com/anthropics/claude-cookbook/blob/main/rag/basic_rag.ipynb",
    },
    {
        "title": "Agentic Workflows",
        "category": "agents",
        "description": "Building autonomous agents with Claude",
        "url": "https://github.com/anthropics/claude-cookbook/blob/main/agents/basic_agent.ipynb",
    },
]


def _load_cookbooks() -> list[dict[str, Any]]:
    """Load cookbooks from file or return built-in fallback."""
    if _COOKBOOKS_PATH.exists():
        try:
            with open(_COOKBOOKS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception as e:
            _logger.warning(f"Failed to load cookbooks from {_COOKBOOKS_PATH}: {e}")
    return _BUILTIN_COOKBOOKS


_COOKBOOKS_CACHE: list[dict[str, Any]] | None = None


def get_cookbooks(refresh: bool = False) -> list[dict[str, Any]]:
    """Get all claude cookbooks."""
    global _COOKBOOKS_CACHE
    if _COOKBOOKS_CACHE is None or refresh:
        _COOKBOOKS_CACHE = _load_cookbooks()
    return _COOKBOOKS_CACHE


def search_cookbooks(query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Search cookbooks by keyword in title, category, or description."""
    query_lower = query.lower()
    results = []
    for c in get_cookbooks():
        if (query_lower in c.get("title", "").lower() 
            or query_lower in c.get("category", "").lower()
            or query_lower in c.get("description", "").lower()):
            results.append(c)
            if len(results) >= limit:
                break
    return results


def get_cookbooks_by_category(category: str) -> list[dict[str, Any]]:
    """Get cookbooks filtered by category."""
    category_lower = category.lower()
    return [
        c for c in get_cookbooks() 
        if c.get("category", "").lower() == category_lower
    ]


def list_categories() -> list[str]:
    """List unique cookbook categories."""
    categories = [c.get("category", "") for c in get_cookbooks() if c.get("category")]
    return sorted(set(categories))


def claude_cookbooks_get_info() -> dict[str, Any]:
    """Return integration info for discovery/registry."""
    return {
        "name": "Claude Cookbooks",
        "repo": "https://github.com/anthropics/claude-cookbook",
        "license": "MIT",
        "available": True,
        "capabilities": [
            "get_cookbooks",
            "search_cookbooks",
            "get_cookbooks_by_category",
            "list_categories",
        ],
        "cookbook_count": len(get_cookbooks()),
    }


__all__ = [
    "is_claude_cookbooks_available",
    "get_cookbooks",
    "search_cookbooks",
    "get_cookbooks_by_category",
    "list_categories",
    "claude_cookbooks_get_info",
    "claude_cookbooks_memory_add",
    "claude_cookbooks_memory_search",
]


def claude_cookbooks_memory_add(text: str, namespace: str = "claude_cookbooks") -> str:
    """Add text to OKTIMAS memory layer under claude_cookbooks namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_add(text, ns=namespace)
    except Exception as e:
        _logger.error(f"Failed to add memory: {e}")
        return f"Error: {e}"


def claude_cookbooks_memory_search(query: str, namespace: str = "claude_cookbooks", k: int = 3) -> list:
    """Search OKTIMAS memory layer for claude_cookbooks namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_search(query, ns=namespace, k=k)
    except Exception as e:
        _logger.error(f"Failed to search memory: {e}")
        return []


_logger.info("Claude Cookbooks integration loaded successfully")