"""PromptSource integration for OKTIMAS.

PromptSource (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bigscience-workshop/promptsource

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROMPTSOURCE_URL',)
_PROMPTSOURCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPTSOURCE_ENDPOINT = _val
        break
_PROMPTSOURCE_AVAILABLE = bool(_PROMPTSOURCE_ENDPOINT)
_PROMPTSOURCE_IMPORT_ERROR = None if _PROMPTSOURCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PromptSource adapter"
)


_logger = logging.getLogger("oktimas.promptsource")


def is_promptsource_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPTSOURCE_AVAILABLE


def promptsource_memory_add(text: str, namespace: str = "promptsource") -> str:
    """Store a note in the OKTIMAS memory layer under the PromptSource namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def promptsource_memory_search(query: str, namespace: str = "promptsource", k: int = 3) -> list:
    """Search OKTIMAS memory for PromptSource notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def promptsource_get_info() -> dict:
    """Return PromptSource integration info for discovery/registry."""
    return {
        "name": "PromptSource",
        "repo": "https://github.com/bigscience-workshop/promptsource",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPTSOURCE_AVAILABLE,
        "load_error": _PROMPTSOURCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_promptsource_available",
            "promptsource_memory_add",
            "promptsource_memory_search",
        ],
    }


__all__ = [
    "is_promptsource_available",
    "promptsource_memory_add",
    "promptsource_memory_search",
    "promptsource_get_info",
]

if _PROMPTSOURCE_AVAILABLE:
    _logger.info("PromptSource adapter configured")
else:
    _logger.debug("PromptSource adapter not configured")
