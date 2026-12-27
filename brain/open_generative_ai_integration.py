"""Open-Generative-AI integration for OKTIMAS.

Open-Generative-AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Anil-matcha/Open-Generative-AI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_GENERATIVE_AI_URL',)
_OPEN_GENERATIVE_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_GENERATIVE_AI_ENDPOINT = _val
        break
_OPEN_GENERATIVE_AI_AVAILABLE = bool(_OPEN_GENERATIVE_AI_ENDPOINT)
_OPEN_GENERATIVE_AI_IMPORT_ERROR = None if _OPEN_GENERATIVE_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open-Generative-AI adapter"
)


_logger = logging.getLogger("oktimas.open_generative_ai")


def is_open_generative_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_GENERATIVE_AI_AVAILABLE


def open_generative_ai_memory_add(text: str, namespace: str = "open_generative_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Open-Generative-AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_generative_ai_memory_search(query: str, namespace: str = "open_generative_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Open-Generative-AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_generative_ai_get_info() -> dict:
    """Return Open-Generative-AI integration info for discovery/registry."""
    return {
        "name": "Open-Generative-AI",
        "repo": "https://github.com/Anil-matcha/Open-Generative-AI",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_GENERATIVE_AI_AVAILABLE,
        "load_error": _OPEN_GENERATIVE_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_generative_ai_available",
            "open_generative_ai_memory_add",
            "open_generative_ai_memory_search",
        ],
    }


__all__ = [
    "is_open_generative_ai_available",
    "open_generative_ai_memory_add",
    "open_generative_ai_memory_search",
    "open_generative_ai_get_info",
]

if _OPEN_GENERATIVE_AI_AVAILABLE:
    _logger.info("Open-Generative-AI adapter configured")
else:
    _logger.debug("Open-Generative-AI adapter not configured")
