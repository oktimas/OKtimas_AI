"""ai-ceo-framework integration for OKTIMAS.

ai-ceo-framework (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/joinclass/ai-ceo-framework

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_CEO_FRAMEWORK_URL',)
_AI_CEO_FRAMEWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_CEO_FRAMEWORK_ENDPOINT = _val
        break
_AI_CEO_FRAMEWORK_AVAILABLE = bool(_AI_CEO_FRAMEWORK_ENDPOINT)
_AI_CEO_FRAMEWORK_IMPORT_ERROR = None if _AI_CEO_FRAMEWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-ceo-framework adapter"
)


_logger = logging.getLogger("oktimas.ai_ceo_framework")


def is_ai_ceo_framework_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_CEO_FRAMEWORK_AVAILABLE


def ai_ceo_framework_memory_add(text: str, namespace: str = "ai_ceo_framework") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-ceo-framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_ceo_framework_memory_search(query: str, namespace: str = "ai_ceo_framework", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-ceo-framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_ceo_framework_get_info() -> dict:
    """Return ai-ceo-framework integration info for discovery/registry."""
    return {
        "name": "ai-ceo-framework",
        "repo": "https://github.com/joinclass/ai-ceo-framework",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_CEO_FRAMEWORK_AVAILABLE,
        "load_error": _AI_CEO_FRAMEWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_ceo_framework_available",
            "ai_ceo_framework_memory_add",
            "ai_ceo_framework_memory_search",
        ],
    }


__all__ = [
    "is_ai_ceo_framework_available",
    "ai_ceo_framework_memory_add",
    "ai_ceo_framework_memory_search",
    "ai_ceo_framework_get_info",
]

if _AI_CEO_FRAMEWORK_AVAILABLE:
    _logger.info("ai-ceo-framework adapter configured")
else:
    _logger.debug("ai-ceo-framework adapter not configured")
