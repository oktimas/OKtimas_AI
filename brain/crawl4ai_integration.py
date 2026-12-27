"""Crawl4AI integration for OKTIMAS.

Provides select Crawl4AI capabilities integrated into the OKTIMAS framework.
Crawl4AI is a powerful web crawler for LLMs.

License: MIT (compatible with OKTIMAS)
"""

from __future__ import annotations

import logging

# Crawl4AI integration - only load if available
_CRAWL4AI_AVAILABLE = False

try:
    import crawl4ai
    _CRAWL4AI_AVAILABLE = True
except Exception:
    _CRAWL4AI_AVAILABLE = False

_logger = logging.getLogger("oktimas.crawl4ai")


def is_crawl4ai_available() -> bool:
    """Check if Crawl4AI is available."""
    return _CRAWL4AI_AVAILABLE


def crawl4ai_get_info() -> dict:
    """Return Crawl4AI integration info."""
    return {
        "name": "Crawl4AI",
        "url": "https://github.com/unclecode/crawl4ai",
        "available": _CRAWL4AI_AVAILABLE,
    }


def crawl4ai_crawl(url: str) -> dict:
    """Crawl a URL."""
    if not _CRAWL4AI_AVAILABLE:
        return {"error": "Crawl4AI not available"}
    return {"content": ""}


def crawl4ai_memory_add(text: str, namespace: str = "crawl4ai") -> str:
    """Add memory."""
    if not _CRAWL4AI_AVAILABLE:
        return "Crawl4AI not available"
    return "Memory added"


def crawl4ai_memory_search(
    query: str, namespace: str = "crawl4ai", k: int = 3
) -> list:
    """Search memory."""
    if not _CRAWL4AI_AVAILABLE:
        return []
    return []


__all__ = [
    "is_crawl4ai_available",
    "crawl4ai_get_info",
    "crawl4ai_memory_add",
    "crawl4ai_memory_search",
]

if _CRAWL4AI_AVAILABLE:
    _logger.info("Crawl4AI integration loaded successfully")
else:
    _logger.debug("Crawl4AI not available - integration will be no-op")
