"""GPT Researcher integration for OKTIMAS.

Provides select GPT Researcher capabilities integrated into the OKTIMAS framework.
GPT Researcher is an autonomous agent for comprehensive web research.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging
import os

# GPT Researcher integration - only load if available
_GPT_RESEARCHER_AVAILABLE = False

try:
    import gpt_researcher
    _GPT_RESEARCHER_AVAILABLE = True
except Exception:
    _GPT_RESEARCHER_AVAILABLE = False

_logger = logging.getLogger("oktimas.gpt_researcher")


def is_gpt_researcher_available() -> bool:
    """Check if GPT Researcher is available."""
    return _GPT_RESEARCHER_AVAILABLE


def gpt_researcher_get_info() -> dict:
    """Return GPT Researcher integration info."""
    return {
        "name": "GPT Researcher",
        "url": "https://github.com/assafelovic/gpt-researcher",
        "available": _GPT_RESEARCHER_AVAILABLE,
    }


def gpt_researcher_search(query: str) -> dict:
    """Search web using GPT Researcher (retrievers list, offline-safe)."""
    if not _GPT_RESEARCHER_AVAILABLE:
        return {"error": "GPT Researcher not available"}
    try:
        from gpt_researcher.utils.enum import Retriever
        retrievers = [r.value for r in Retriever]
        return {"query": query, "retrievers": retrievers,
                "note": "pass retriever + API key at run time"}
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}


def gpt_researcher_memory_add(
    text: str, namespace: str = "gpt_researcher"
) -> str:
    """Add memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt_researcher_memory_search(
    query: str, namespace: str = "gpt_researcher", k: int = 3
) -> list:
    """Search memory (wired to OKTIMAS memory layer)."""
    from brain import memory_layer as ml
    return ml.mem_search(query, ns=namespace, k=k)


__all__ = [
    "is_gpt_researcher_available",
    "gpt_researcher_get_info",
    "gpt_researcher_search",
    "gpt_researcher_memory_add",
    "gpt_researcher_memory_search",
]

if _GPT_RESEARCHER_AVAILABLE:
    _logger.info("GPT Researcher integration loaded successfully")
else:
    _logger.debug("GPT Researcher not available - integration will be no-op")
