"""ai-engineering-hub integration for OKTIMAS.

ai-engineering-hub (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/patchy631/ai-engineering-hub

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PATCHY631_AI_ENGINEERING_HUB_URL',)
_PATCHY631_AI_ENGINEERING_HUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PATCHY631_AI_ENGINEERING_HUB_ENDPOINT = _val
        break
_PATCHY631_AI_ENGINEERING_HUB_AVAILABLE = bool(_PATCHY631_AI_ENGINEERING_HUB_ENDPOINT)
_PATCHY631_AI_ENGINEERING_HUB_IMPORT_ERROR = None if _PATCHY631_AI_ENGINEERING_HUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-engineering-hub adapter"
)


_logger = logging.getLogger("oktimas.patchy631_ai_engineering_hub")


def is_patchy631_ai_engineering_hub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PATCHY631_AI_ENGINEERING_HUB_AVAILABLE


def patchy631_ai_engineering_hub_memory_add(text: str, namespace: str = "patchy631_ai_engineering_hub") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-engineering-hub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def patchy631_ai_engineering_hub_memory_search(query: str, namespace: str = "patchy631_ai_engineering_hub", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-engineering-hub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def patchy631_ai_engineering_hub_get_info() -> dict:
    """Return ai-engineering-hub integration info for discovery/registry."""
    return {
        "name": "ai-engineering-hub",
        "repo": "https://github.com/patchy631/ai-engineering-hub",
        "license": "MIT",
        "kind": "adapter",
        "available": _PATCHY631_AI_ENGINEERING_HUB_AVAILABLE,
        "load_error": _PATCHY631_AI_ENGINEERING_HUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_patchy631_ai_engineering_hub_available",
            "patchy631_ai_engineering_hub_memory_add",
            "patchy631_ai_engineering_hub_memory_search",
        ],
    }


__all__ = [
    "is_patchy631_ai_engineering_hub_available",
    "patchy631_ai_engineering_hub_memory_add",
    "patchy631_ai_engineering_hub_memory_search",
    "patchy631_ai_engineering_hub_get_info",
]

if _PATCHY631_AI_ENGINEERING_HUB_AVAILABLE:
    _logger.info("ai-engineering-hub adapter configured")
else:
    _logger.debug("ai-engineering-hub adapter not configured")
