"""AI-Papers-of-the-Week integration for OKTIMAS.

AI-Papers-of-the-Week (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dair-ai/AI-Papers-of-the-Week

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_PAPERS_OF_THE_WEEK_URL',)
_AI_PAPERS_OF_THE_WEEK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_PAPERS_OF_THE_WEEK_ENDPOINT = _val
        break
_AI_PAPERS_OF_THE_WEEK_AVAILABLE = bool(_AI_PAPERS_OF_THE_WEEK_ENDPOINT)
_AI_PAPERS_OF_THE_WEEK_IMPORT_ERROR = None if _AI_PAPERS_OF_THE_WEEK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI-Papers-of-the-Week adapter"
)


_logger = logging.getLogger("oktimas.ai_papers_of_the_week")


def is_ai_papers_of_the_week_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_PAPERS_OF_THE_WEEK_AVAILABLE


def ai_papers_of_the_week_memory_add(text: str, namespace: str = "ai_papers_of_the_week") -> str:
    """Store a note in the OKTIMAS memory layer under the AI-Papers-of-the-Week namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_papers_of_the_week_memory_search(query: str, namespace: str = "ai_papers_of_the_week", k: int = 3) -> list:
    """Search OKTIMAS memory for AI-Papers-of-the-Week notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_papers_of_the_week_get_info() -> dict:
    """Return AI-Papers-of-the-Week integration info for discovery/registry."""
    return {
        "name": "AI-Papers-of-the-Week",
        "repo": "https://github.com/dair-ai/AI-Papers-of-the-Week",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_PAPERS_OF_THE_WEEK_AVAILABLE,
        "load_error": _AI_PAPERS_OF_THE_WEEK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_papers_of_the_week_available",
            "ai_papers_of_the_week_memory_add",
            "ai_papers_of_the_week_memory_search",
        ],
    }


__all__ = [
    "is_ai_papers_of_the_week_available",
    "ai_papers_of_the_week_memory_add",
    "ai_papers_of_the_week_memory_search",
    "ai_papers_of_the_week_get_info",
]

if _AI_PAPERS_OF_THE_WEEK_AVAILABLE:
    _logger.info("AI-Papers-of-the-Week adapter configured")
else:
    _logger.debug("AI-Papers-of-the-Week adapter not configured")
