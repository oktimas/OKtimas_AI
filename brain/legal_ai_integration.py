"""topics/legal-ai integration for OKTIMAS.

topics/legal-ai (unverified) [1232] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/topics/legal-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LEGAL_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEGAL_AI_ENDPOINT = _val
        break
_LEGAL_AI_AVAILABLE = bool(_LEGAL_AI_ENDPOINT)
_LEGAL_AI_IMPORT_ERROR = None if _LEGAL_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the topics/legal-ai adapter"
)


_logger = logging.getLogger("oktimas.legal_ai")


def is_legal_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEGAL_AI_AVAILABLE


def legal_ai_memory_add(text: str, namespace: str = "legal_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the topics/legal-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def legal_ai_memory_search(query: str, namespace: str = "legal_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for topics/legal-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def legal_ai_get_info() -> dict:
    """Return topics/legal-ai integration info for discovery/registry."""
    return {
        "name": "topics/legal-ai",
        "repo": "https://github.com/topics/legal-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEGAL_AI_AVAILABLE,
        "load_error": _LEGAL_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_legal_ai_available",
            "legal_ai_memory_add",
            "legal_ai_memory_search",
        ],
    }


__all__ = [
    "is_legal_ai_available",
    "legal_ai_memory_add",
    "legal_ai_memory_search",
    "legal_ai_get_info",
]

if _LEGAL_AI_AVAILABLE:
    _logger.info("topics/legal-ai adapter configured")
else:
    _logger.debug("topics/legal-ai adapter not configured")
