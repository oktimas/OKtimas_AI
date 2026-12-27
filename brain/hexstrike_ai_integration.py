"""hexstrike-ai integration for OKTIMAS.

hexstrike-ai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/0x4m4/hexstrike-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEXSTRIKE_AI_URL',)
_HEXSTRIKE_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEXSTRIKE_AI_ENDPOINT = _val
        break
_HEXSTRIKE_AI_AVAILABLE = bool(_HEXSTRIKE_AI_ENDPOINT)
_HEXSTRIKE_AI_IMPORT_ERROR = None if _HEXSTRIKE_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hexstrike-ai adapter"
)


_logger = logging.getLogger("oktimas.hexstrike_ai")


def is_hexstrike_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEXSTRIKE_AI_AVAILABLE


def hexstrike_ai_memory_add(text: str, namespace: str = "hexstrike_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the hexstrike-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hexstrike_ai_memory_search(query: str, namespace: str = "hexstrike_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for hexstrike-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hexstrike_ai_get_info() -> dict:
    """Return hexstrike-ai integration info for discovery/registry."""
    return {
        "name": "hexstrike-ai",
        "repo": "https://github.com/0x4m4/hexstrike-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _HEXSTRIKE_AI_AVAILABLE,
        "load_error": _HEXSTRIKE_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hexstrike_ai_available",
            "hexstrike_ai_memory_add",
            "hexstrike_ai_memory_search",
        ],
    }


__all__ = [
    "is_hexstrike_ai_available",
    "hexstrike_ai_memory_add",
    "hexstrike_ai_memory_search",
    "hexstrike_ai_get_info",
]

if _HEXSTRIKE_AI_AVAILABLE:
    _logger.info("hexstrike-ai adapter configured")
else:
    _logger.debug("hexstrike-ai adapter not configured")
