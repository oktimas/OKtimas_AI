"""awesome-chatgpt-prompts integration for OKTIMAS.

Provides access to curated ChatGPT prompts from the awesome-chatgpt-prompts repository.

License: CC0-1.0 (compatible with OKTIMAS)
Original: https://github.com/f/prompts.chat
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

_logger = logging.getLogger("oktimas.awesome_chatgpt_prompts")

def is_awesome_chatgpt_prompts_available() -> bool:
    """Check if awesome-chatgpt-prompts integration is available."""
    return True  # Always available - uses built-in data

# Default prompts data path
_PROMPTS_PATH = Path(__file__).parent.parent / "data" / "awesome_chatgpt_prompts.json"

# Built-in fallback prompts (subset)
_BUILTIN_PROMPTS = [
    {
        "act": "Linux Terminal",
        "prompt": "I want you to act as a linux terminal. I will type commands and you will reply with what the terminal should show...",
    },
    {
        "act": "English Translator and Improver",
        "prompt": "I want you to act as an English translator, spelling corrector and improver...",
    },
    {
        "act": "Position Interviewer",
        "prompt": "I want you to act as an interviewer. I will be the candidate and you will ask me the interview questions...",
    },
    {
        "act": "JavaScript Console",
        "prompt": "I want you to act as a javascript console. I will type commands and you will reply with what the javascript console should show...",
    },
    {
        "act": "Excel Sheet",
        "prompt": "I want you to act as a text based excel. You'll only reply me the text-based 10 rows excel sheet with row numbers and cell letters as columns (A to L)...",
    },
]


def _load_prompts() -> list[dict[str, Any]]:
    """Load prompts from file or return built-in fallback."""
    if _PROMPTS_PATH.exists():
        try:
            with open(_PROMPTS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
        except Exception as e:
            _logger.warning(f"Failed to load prompts from {_PROMPTS_PATH}: {e}")
    return _BUILTIN_PROMPTS


_PROMPTS_CACHE: list[dict[str, Any]] | None = None


def get_prompts(refresh: bool = False) -> list[dict[str, Any]]:
    """Get all awesome-chatgpt-prompts."""
    global _PROMPTS_CACHE
    if _PROMPTS_CACHE is None or refresh:
        _PROMPTS_CACHE = _load_prompts()
    return _PROMPTS_CACHE


def search_prompts(query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Search prompts by keyword in act or prompt text."""
    query_lower = query.lower()
    results = []
    for p in get_prompts():
        if query_lower in p.get("act", "").lower() or query_lower in p.get("prompt", "").lower():
            results.append(p)
            if len(results) >= limit:
                break
    return results


def get_prompt_by_act(act: str) -> dict[str, Any] | None:
    """Get a specific prompt by its act name (exact match)."""
    for p in get_prompts():
        if p.get("act", "").lower() == act.lower():
            return p
    return None


def list_categories() -> list[str]:
    """List unique act categories."""
    acts = [p.get("act", "") for p in get_prompts() if p.get("act")]
    return sorted(set(acts))


def awesome_chatgpt_prompts_get_info() -> dict[str, Any]:
    """Return integration info for discovery/registry."""
    return {
        "name": "awesome-chatgpt-prompts",
        "repo": "https://github.com/f/prompts.chat",
        "license": "CC0-1.0",
        "available": True,
        "capabilities": [
            "get_prompts",
            "search_prompts",
            "get_prompt_by_act",
            "list_categories",
        ],
        "prompt_count": len(get_prompts()),
    }

def awesome_chatgpt_prompts_memory_add(text: str, namespace: str = "awesome_chatgpt_prompts") -> str:
    """Add text to OKTIMAS memory layer under awesome_chatgpt_prompts namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_add(text, ns=namespace)
    except Exception as e:
        _logger.error(f"Failed to add memory: {e}")
        return f"Error: {e}"


def awesome_chatgpt_prompts_memory_search(query: str, namespace: str = "awesome_chatgpt_prompts", k: int = 3) -> list:
    """Search OKTIMAS memory layer for awesome_chatgpt_prompts namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_search(query, ns=namespace, k=k)
    except Exception as e:
        _logger.error(f"Failed to search memory: {e}")
        return []


__all__ = [
    "is_awesome_chatgpt_prompts_available",
    "get_prompts",
    "search_prompts",
    "get_prompt_by_act",
    "list_categories",
    "awesome_chatgpt_prompts_get_info",
    "awesome_chatgpt_prompts_memory_add",
    "awesome_chatgpt_prompts_memory_search",
]
_logger.info("awesome-chatgpt-prompts integration loaded successfully")