"""Paperless-AI integration for OKTIMAS.

Paperless-AI (unverified) [649] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/clusterzx/paperless-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PAPERLESS_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAPERLESS_AI_ENDPOINT = _val
        break
_PAPERLESS_AI_AVAILABLE = bool(_PAPERLESS_AI_ENDPOINT)
_PAPERLESS_AI_IMPORT_ERROR = None if _PAPERLESS_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Paperless-AI adapter"
)


_logger = logging.getLogger("oktimas.paperless_ai")


def is_paperless_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAPERLESS_AI_AVAILABLE


def paperless_ai_memory_add(text: str, namespace: str = "paperless_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Paperless-AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paperless_ai_memory_search(query: str, namespace: str = "paperless_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Paperless-AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paperless_ai_get_info() -> dict:
    """Return Paperless-AI integration info for discovery/registry."""
    return {
        "name": "Paperless-AI",
        "repo": "https://github.com/clusterzx/paperless-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAPERLESS_AI_AVAILABLE,
        "load_error": _PAPERLESS_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paperless_ai_available",
            "paperless_ai_memory_add",
            "paperless_ai_memory_search",
        ],
    }


__all__ = [
    "is_paperless_ai_available",
    "paperless_ai_memory_add",
    "paperless_ai_memory_search",
    "paperless_ai_get_info",
]

if _PAPERLESS_AI_AVAILABLE:
    _logger.info("Paperless-AI adapter configured")
else:
    _logger.debug("Paperless-AI adapter not configured")
