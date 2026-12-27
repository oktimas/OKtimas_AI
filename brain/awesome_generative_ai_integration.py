"""awesome-generative-ai integration for OKTIMAS.

awesome-generative-ai (unverified) [635] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/steven2358/awesome-generative-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_GENERATIVE_AI_URL',)
_AWESOME_GENERATIVE_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_GENERATIVE_AI_ENDPOINT = _val
        break
_AWESOME_GENERATIVE_AI_AVAILABLE = bool(_AWESOME_GENERATIVE_AI_ENDPOINT)
_AWESOME_GENERATIVE_AI_IMPORT_ERROR = None if _AWESOME_GENERATIVE_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-generative-ai adapter"
)


_logger = logging.getLogger("oktimas.awesome_generative_ai")


def is_awesome_generative_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_GENERATIVE_AI_AVAILABLE


def awesome_generative_ai_memory_add(text: str, namespace: str = "awesome_generative_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-generative-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_generative_ai_memory_search(query: str, namespace: str = "awesome_generative_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-generative-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_generative_ai_get_info() -> dict:
    """Return awesome-generative-ai integration info for discovery/registry."""
    return {
        "name": "awesome-generative-ai",
        "repo": "https://github.com/steven2358/awesome-generative-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_GENERATIVE_AI_AVAILABLE,
        "load_error": _AWESOME_GENERATIVE_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_generative_ai_available",
            "awesome_generative_ai_memory_add",
            "awesome_generative_ai_memory_search",
        ],
    }


__all__ = [
    "is_awesome_generative_ai_available",
    "awesome_generative_ai_memory_add",
    "awesome_generative_ai_memory_search",
    "awesome_generative_ai_get_info",
]

if _AWESOME_GENERATIVE_AI_AVAILABLE:
    _logger.info("awesome-generative-ai adapter configured")
else:
    _logger.debug("awesome-generative-ai adapter not configured")
