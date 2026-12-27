"""ruoyi-ai integration for OKTIMAS.

ruoyi-ai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ageerle/ruoyi-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUOYI_AI_URL',)
_RUOYI_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUOYI_AI_ENDPOINT = _val
        break
_RUOYI_AI_AVAILABLE = bool(_RUOYI_AI_ENDPOINT)
_RUOYI_AI_IMPORT_ERROR = None if _RUOYI_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ruoyi-ai adapter"
)


_logger = logging.getLogger("oktimas.ruoyi_ai")


def is_ruoyi_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUOYI_AI_AVAILABLE


def ruoyi_ai_memory_add(text: str, namespace: str = "ruoyi_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the ruoyi-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ruoyi_ai_memory_search(query: str, namespace: str = "ruoyi_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for ruoyi-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ruoyi_ai_get_info() -> dict:
    """Return ruoyi-ai integration info for discovery/registry."""
    return {
        "name": "ruoyi-ai",
        "repo": "https://github.com/ageerle/ruoyi-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUOYI_AI_AVAILABLE,
        "load_error": _RUOYI_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ruoyi_ai_available",
            "ruoyi_ai_memory_add",
            "ruoyi_ai_memory_search",
        ],
    }


__all__ = [
    "is_ruoyi_ai_available",
    "ruoyi_ai_memory_add",
    "ruoyi_ai_memory_search",
    "ruoyi_ai_get_info",
]

if _RUOYI_AI_AVAILABLE:
    _logger.info("ruoyi-ai adapter configured")
else:
    _logger.debug("ruoyi-ai adapter not configured")
