"""Tortoise TTS integration for OKTIMAS.

Tortoise TTS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neonbjb/tortoise-tts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TORTOISE_TTS_URL',)
_TORTOISE_TTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TORTOISE_TTS_ENDPOINT = _val
        break
_TORTOISE_TTS_AVAILABLE = bool(_TORTOISE_TTS_ENDPOINT)
_TORTOISE_TTS_IMPORT_ERROR = None if _TORTOISE_TTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tortoise TTS adapter"
)


_logger = logging.getLogger("oktimas.tortoise_tts")


def is_tortoise_tts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TORTOISE_TTS_AVAILABLE


def tortoise_tts_memory_add(text: str, namespace: str = "tortoise_tts") -> str:
    """Store a note in the OKTIMAS memory layer under the Tortoise TTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tortoise_tts_memory_search(query: str, namespace: str = "tortoise_tts", k: int = 3) -> list:
    """Search OKTIMAS memory for Tortoise TTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tortoise_tts_get_info() -> dict:
    """Return Tortoise TTS integration info for discovery/registry."""
    return {
        "name": "Tortoise TTS",
        "repo": "https://github.com/neonbjb/tortoise-tts",
        "license": "unverified",
        "kind": "adapter",
        "available": _TORTOISE_TTS_AVAILABLE,
        "load_error": _TORTOISE_TTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tortoise_tts_available",
            "tortoise_tts_memory_add",
            "tortoise_tts_memory_search",
        ],
    }


__all__ = [
    "is_tortoise_tts_available",
    "tortoise_tts_memory_add",
    "tortoise_tts_memory_search",
    "tortoise_tts_get_info",
]

if _TORTOISE_TTS_AVAILABLE:
    _logger.info("Tortoise TTS adapter configured")
else:
    _logger.debug("Tortoise TTS adapter not configured")
