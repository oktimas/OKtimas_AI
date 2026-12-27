"""deep-research integration for OKTIMAS.

deep-research (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dzhng/deep-research

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEP_RESEARCH_URL',)
_DEEP_RESEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEP_RESEARCH_ENDPOINT = _val
        break
_DEEP_RESEARCH_AVAILABLE = bool(_DEEP_RESEARCH_ENDPOINT)
_DEEP_RESEARCH_IMPORT_ERROR = None if _DEEP_RESEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deep-research adapter"
)


_logger = logging.getLogger("oktimas.deep_research")


def is_deep_research_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEP_RESEARCH_AVAILABLE


def deep_research_memory_add(text: str, namespace: str = "deep_research") -> str:
    """Store a note in the OKTIMAS memory layer under the deep-research namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deep_research_memory_search(query: str, namespace: str = "deep_research", k: int = 3) -> list:
    """Search OKTIMAS memory for deep-research notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deep_research_get_info() -> dict:
    """Return deep-research integration info for discovery/registry."""
    return {
        "name": "deep-research",
        "repo": "https://github.com/dzhng/deep-research",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEP_RESEARCH_AVAILABLE,
        "load_error": _DEEP_RESEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deep_research_available",
            "deep_research_memory_add",
            "deep_research_memory_search",
        ],
    }


__all__ = [
    "is_deep_research_available",
    "deep_research_memory_add",
    "deep_research_memory_search",
    "deep_research_get_info",
]

if _DEEP_RESEARCH_AVAILABLE:
    _logger.info("deep-research adapter configured")
else:
    _logger.debug("deep-research adapter not configured")
