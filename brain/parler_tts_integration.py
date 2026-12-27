"""Parler-TTS integration for OKTIMAS.

Parler-TTS (unverified) [191] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/parler-tts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PARLER_TTS_URL',)
_PARLER_TTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PARLER_TTS_ENDPOINT = _val
        break
_PARLER_TTS_AVAILABLE = bool(_PARLER_TTS_ENDPOINT)
_PARLER_TTS_IMPORT_ERROR = None if _PARLER_TTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Parler-TTS adapter"
)


_logger = logging.getLogger("oktimas.parler_tts")


def is_parler_tts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PARLER_TTS_AVAILABLE


def parler_tts_memory_add(text: str, namespace: str = "parler_tts") -> str:
    """Store a note in the OKTIMAS memory layer under the Parler-TTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def parler_tts_memory_search(query: str, namespace: str = "parler_tts", k: int = 3) -> list:
    """Search OKTIMAS memory for Parler-TTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def parler_tts_get_info() -> dict:
    """Return Parler-TTS integration info for discovery/registry."""
    return {
        "name": "Parler-TTS",
        "repo": "https://github.com/huggingface/parler-tts",
        "license": "unverified",
        "kind": "adapter",
        "available": _PARLER_TTS_AVAILABLE,
        "load_error": _PARLER_TTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_parler_tts_available",
            "parler_tts_memory_add",
            "parler_tts_memory_search",
        ],
    }


__all__ = [
    "is_parler_tts_available",
    "parler_tts_memory_add",
    "parler_tts_memory_search",
    "parler_tts_get_info",
]

if _PARLER_TTS_AVAILABLE:
    _logger.info("Parler-TTS adapter configured")
else:
    _logger.debug("Parler-TTS adapter not configured")
