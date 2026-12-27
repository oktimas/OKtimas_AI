"""Scrapegraph-ai integration for OKTIMAS.

Scrapegraph-ai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ScrapeGraphAI/Scrapegraph-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCRAPEGRAPH_AI_URL',)
_SCRAPEGRAPH_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCRAPEGRAPH_AI_ENDPOINT = _val
        break
_SCRAPEGRAPH_AI_AVAILABLE = bool(_SCRAPEGRAPH_AI_ENDPOINT)
_SCRAPEGRAPH_AI_IMPORT_ERROR = None if _SCRAPEGRAPH_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Scrapegraph-ai adapter"
)


_logger = logging.getLogger("oktimas.scrapegraph_ai")


def is_scrapegraph_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCRAPEGRAPH_AI_AVAILABLE


def scrapegraph_ai_memory_add(text: str, namespace: str = "scrapegraph_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Scrapegraph-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scrapegraph_ai_memory_search(query: str, namespace: str = "scrapegraph_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Scrapegraph-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scrapegraph_ai_get_info() -> dict:
    """Return Scrapegraph-ai integration info for discovery/registry."""
    return {
        "name": "Scrapegraph-ai",
        "repo": "https://github.com/ScrapeGraphAI/Scrapegraph-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCRAPEGRAPH_AI_AVAILABLE,
        "load_error": _SCRAPEGRAPH_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scrapegraph_ai_available",
            "scrapegraph_ai_memory_add",
            "scrapegraph_ai_memory_search",
        ],
    }


__all__ = [
    "is_scrapegraph_ai_available",
    "scrapegraph_ai_memory_add",
    "scrapegraph_ai_memory_search",
    "scrapegraph_ai_get_info",
]

if _SCRAPEGRAPH_AI_AVAILABLE:
    _logger.info("Scrapegraph-ai adapter configured")
else:
    _logger.debug("Scrapegraph-ai adapter not configured")
