"""CPPT AI integration for OKTIMAS.

CPPT AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fra150/cpptai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CPPT_AI_URL',)
_CPPT_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CPPT_AI_ENDPOINT = _val
        break
_CPPT_AI_AVAILABLE = bool(_CPPT_AI_ENDPOINT)
_CPPT_AI_IMPORT_ERROR = None if _CPPT_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CPPT AI adapter"
)


_logger = logging.getLogger("oktimas.cppt_ai")


def is_cppt_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CPPT_AI_AVAILABLE


def cppt_ai_memory_add(text: str, namespace: str = "cppt_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the CPPT AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cppt_ai_memory_search(query: str, namespace: str = "cppt_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for CPPT AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cppt_ai_get_info() -> dict:
    """Return CPPT AI integration info for discovery/registry."""
    return {
        "name": "CPPT AI",
        "repo": "https://github.com/fra150/cpptai",
        "license": "unverified",
        "kind": "adapter",
        "available": _CPPT_AI_AVAILABLE,
        "load_error": _CPPT_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cppt_ai_available",
            "cppt_ai_memory_add",
            "cppt_ai_memory_search",
        ],
    }


__all__ = [
    "is_cppt_ai_available",
    "cppt_ai_memory_add",
    "cppt_ai_memory_search",
    "cppt_ai_get_info",
]

if _CPPT_AI_AVAILABLE:
    _logger.info("CPPT AI adapter configured")
else:
    _logger.debug("CPPT AI adapter not configured")
