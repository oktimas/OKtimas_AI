"""crawl4ai integration for OKTIMAS.

crawl4ai (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unclecode/crawl4ai

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNCLECODE_CRAWL4AI_URL',)
_UNCLECODE_CRAWL4AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNCLECODE_CRAWL4AI_ENDPOINT = _val
        break
_UNCLECODE_CRAWL4AI_AVAILABLE = bool(_UNCLECODE_CRAWL4AI_ENDPOINT)
_UNCLECODE_CRAWL4AI_IMPORT_ERROR = None if _UNCLECODE_CRAWL4AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the crawl4ai adapter"
)


_logger = logging.getLogger("oktimas.unclecode_crawl4ai")


def is_unclecode_crawl4ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNCLECODE_CRAWL4AI_AVAILABLE


def unclecode_crawl4ai_memory_add(text: str, namespace: str = "unclecode_crawl4ai") -> str:
    """Store a note in the OKTIMAS memory layer under the crawl4ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unclecode_crawl4ai_memory_search(query: str, namespace: str = "unclecode_crawl4ai", k: int = 3) -> list:
    """Search OKTIMAS memory for crawl4ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unclecode_crawl4ai_get_info() -> dict:
    """Return crawl4ai integration info for discovery/registry."""
    return {
        "name": "crawl4ai",
        "repo": "https://github.com/unclecode/crawl4ai",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _UNCLECODE_CRAWL4AI_AVAILABLE,
        "load_error": _UNCLECODE_CRAWL4AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unclecode_crawl4ai_available",
            "unclecode_crawl4ai_memory_add",
            "unclecode_crawl4ai_memory_search",
        ],
    }


__all__ = [
    "is_unclecode_crawl4ai_available",
    "unclecode_crawl4ai_memory_add",
    "unclecode_crawl4ai_memory_search",
    "unclecode_crawl4ai_get_info",
]

if _UNCLECODE_CRAWL4AI_AVAILABLE:
    _logger.info("crawl4ai adapter configured")
else:
    _logger.debug("crawl4ai adapter not configured")
