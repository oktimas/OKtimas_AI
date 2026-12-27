"""Orpheus-TTS integration for OKTIMAS.

Orpheus-TTS (unverified) [184] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/canopyai/Orpheus-TTS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORPHEUS_TTS_URL',)
_ORPHEUS_TTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORPHEUS_TTS_ENDPOINT = _val
        break
_ORPHEUS_TTS_AVAILABLE = bool(_ORPHEUS_TTS_ENDPOINT)
_ORPHEUS_TTS_IMPORT_ERROR = None if _ORPHEUS_TTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Orpheus-TTS adapter"
)


_logger = logging.getLogger("oktimas.orpheus_tts")


def is_orpheus_tts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORPHEUS_TTS_AVAILABLE


def orpheus_tts_memory_add(text: str, namespace: str = "orpheus_tts") -> str:
    """Store a note in the OKTIMAS memory layer under the Orpheus-TTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orpheus_tts_memory_search(query: str, namespace: str = "orpheus_tts", k: int = 3) -> list:
    """Search OKTIMAS memory for Orpheus-TTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orpheus_tts_get_info() -> dict:
    """Return Orpheus-TTS integration info for discovery/registry."""
    return {
        "name": "Orpheus-TTS",
        "repo": "https://github.com/canopyai/Orpheus-TTS",
        "license": "unverified",
        "kind": "adapter",
        "available": _ORPHEUS_TTS_AVAILABLE,
        "load_error": _ORPHEUS_TTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orpheus_tts_available",
            "orpheus_tts_memory_add",
            "orpheus_tts_memory_search",
        ],
    }


__all__ = [
    "is_orpheus_tts_available",
    "orpheus_tts_memory_add",
    "orpheus_tts_memory_search",
    "orpheus_tts_get_info",
]

if _ORPHEUS_TTS_AVAILABLE:
    _logger.info("Orpheus-TTS adapter configured")
else:
    _logger.debug("Orpheus-TTS adapter not configured")
