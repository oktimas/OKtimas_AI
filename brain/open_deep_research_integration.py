"""open_deep_research integration for OKTIMAS.

open_deep_research (unverified) [1331] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/langchain-ai/open_deep_research

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPEN_DEEP_RESEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_DEEP_RESEARCH_ENDPOINT = _val
        break
_OPEN_DEEP_RESEARCH_AVAILABLE = bool(_OPEN_DEEP_RESEARCH_ENDPOINT)
_OPEN_DEEP_RESEARCH_IMPORT_ERROR = None if _OPEN_DEEP_RESEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open_deep_research adapter"
)


_logger = logging.getLogger("oktimas.open_deep_research")


def is_open_deep_research_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_DEEP_RESEARCH_AVAILABLE


def open_deep_research_memory_add(text: str, namespace: str = "open_deep_research") -> str:
    """Store a note in the OKTIMAS memory layer under the open_deep_research namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_deep_research_memory_search(query: str, namespace: str = "open_deep_research", k: int = 3) -> list:
    """Search OKTIMAS memory for open_deep_research notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_deep_research_get_info() -> dict:
    """Return open_deep_research integration info for discovery/registry."""
    return {
        "name": "open_deep_research",
        "repo": "https://github.com/langchain-ai/open_deep_research",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_DEEP_RESEARCH_AVAILABLE,
        "load_error": _OPEN_DEEP_RESEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_deep_research_available",
            "open_deep_research_memory_add",
            "open_deep_research_memory_search",
        ],
    }


__all__ = [
    "is_open_deep_research_available",
    "open_deep_research_memory_add",
    "open_deep_research_memory_search",
    "open_deep_research_get_info",
]

if _OPEN_DEEP_RESEARCH_AVAILABLE:
    _logger.info("open_deep_research adapter configured")
else:
    _logger.debug("open_deep_research adapter not configured")
