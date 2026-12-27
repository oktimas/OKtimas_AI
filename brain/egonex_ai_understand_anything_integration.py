"""Understand-Anything integration for OKTIMAS.

Understand-Anything (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/egonex-ai/understand-anything

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EGONEX_AI_UNDERSTAND_ANYTHING_URL',)
_EGONEX_AI_UNDERSTAND_ANYTHING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EGONEX_AI_UNDERSTAND_ANYTHING_ENDPOINT = _val
        break
_EGONEX_AI_UNDERSTAND_ANYTHING_AVAILABLE = bool(_EGONEX_AI_UNDERSTAND_ANYTHING_ENDPOINT)
_EGONEX_AI_UNDERSTAND_ANYTHING_IMPORT_ERROR = None if _EGONEX_AI_UNDERSTAND_ANYTHING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Understand-Anything adapter"
)


_logger = logging.getLogger("oktimas.egonex_ai_understand_anything")


def is_egonex_ai_understand_anything_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EGONEX_AI_UNDERSTAND_ANYTHING_AVAILABLE


def egonex_ai_understand_anything_memory_add(text: str, namespace: str = "egonex_ai_understand_anything") -> str:
    """Store a note in the OKTIMAS memory layer under the Understand-Anything namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def egonex_ai_understand_anything_memory_search(query: str, namespace: str = "egonex_ai_understand_anything", k: int = 3) -> list:
    """Search OKTIMAS memory for Understand-Anything notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def egonex_ai_understand_anything_get_info() -> dict:
    """Return Understand-Anything integration info for discovery/registry."""
    return {
        "name": "Understand-Anything",
        "repo": "https://github.com/egonex-ai/understand-anything",
        "license": "MIT",
        "kind": "adapter",
        "available": _EGONEX_AI_UNDERSTAND_ANYTHING_AVAILABLE,
        "load_error": _EGONEX_AI_UNDERSTAND_ANYTHING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_egonex_ai_understand_anything_available",
            "egonex_ai_understand_anything_memory_add",
            "egonex_ai_understand_anything_memory_search",
        ],
    }


__all__ = [
    "is_egonex_ai_understand_anything_available",
    "egonex_ai_understand_anything_memory_add",
    "egonex_ai_understand_anything_memory_search",
    "egonex_ai_understand_anything_get_info",
]

if _EGONEX_AI_UNDERSTAND_ANYTHING_AVAILABLE:
    _logger.info("Understand-Anything adapter configured")
else:
    _logger.debug("Understand-Anything adapter not configured")
