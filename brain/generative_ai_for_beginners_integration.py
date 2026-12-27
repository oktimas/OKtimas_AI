"""generative-ai-for-beginners integration for OKTIMAS.

generative-ai-for-beginners (unverified) [1367] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/generative-ai-for-beginners

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GENERATIVE_AI_FOR_BEGINNERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENERATIVE_AI_FOR_BEGINNERS_ENDPOINT = _val
        break
_GENERATIVE_AI_FOR_BEGINNERS_AVAILABLE = bool(_GENERATIVE_AI_FOR_BEGINNERS_ENDPOINT)
_GENERATIVE_AI_FOR_BEGINNERS_IMPORT_ERROR = None if _GENERATIVE_AI_FOR_BEGINNERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the generative-ai-for-beginners adapter"
)


_logger = logging.getLogger("oktimas.generative_ai_for_beginners")


def is_generative_ai_for_beginners_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENERATIVE_AI_FOR_BEGINNERS_AVAILABLE


def generative_ai_for_beginners_memory_add(text: str, namespace: str = "generative_ai_for_beginners") -> str:
    """Store a note in the OKTIMAS memory layer under the generative-ai-for-beginners namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def generative_ai_for_beginners_memory_search(query: str, namespace: str = "generative_ai_for_beginners", k: int = 3) -> list:
    """Search OKTIMAS memory for generative-ai-for-beginners notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def generative_ai_for_beginners_get_info() -> dict:
    """Return generative-ai-for-beginners integration info for discovery/registry."""
    return {
        "name": "generative-ai-for-beginners",
        "repo": "https://github.com/microsoft/generative-ai-for-beginners",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENERATIVE_AI_FOR_BEGINNERS_AVAILABLE,
        "load_error": _GENERATIVE_AI_FOR_BEGINNERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_generative_ai_for_beginners_available",
            "generative_ai_for_beginners_memory_add",
            "generative_ai_for_beginners_memory_search",
        ],
    }


__all__ = [
    "is_generative_ai_for_beginners_available",
    "generative_ai_for_beginners_memory_add",
    "generative_ai_for_beginners_memory_search",
    "generative_ai_for_beginners_get_info",
]

if _GENERATIVE_AI_FOR_BEGINNERS_AVAILABLE:
    _logger.info("generative-ai-for-beginners adapter configured")
else:
    _logger.debug("generative-ai-for-beginners adapter not configured")
