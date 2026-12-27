"""Kani-TTS integration for OKTIMAS.

Kani-TTS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nineninesix-ai/kani-tts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KANI_TTS_URL',)
_KANI_TTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KANI_TTS_ENDPOINT = _val
        break
_KANI_TTS_AVAILABLE = bool(_KANI_TTS_ENDPOINT)
_KANI_TTS_IMPORT_ERROR = None if _KANI_TTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kani-TTS adapter"
)


_logger = logging.getLogger("oktimas.kani_tts")


def is_kani_tts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KANI_TTS_AVAILABLE


def kani_tts_memory_add(text: str, namespace: str = "kani_tts") -> str:
    """Store a note in the OKTIMAS memory layer under the Kani-TTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kani_tts_memory_search(query: str, namespace: str = "kani_tts", k: int = 3) -> list:
    """Search OKTIMAS memory for Kani-TTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kani_tts_get_info() -> dict:
    """Return Kani-TTS integration info for discovery/registry."""
    return {
        "name": "Kani-TTS",
        "repo": "https://github.com/nineninesix-ai/kani-tts",
        "license": "unverified",
        "kind": "adapter",
        "available": _KANI_TTS_AVAILABLE,
        "load_error": _KANI_TTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kani_tts_available",
            "kani_tts_memory_add",
            "kani_tts_memory_search",
        ],
    }


__all__ = [
    "is_kani_tts_available",
    "kani_tts_memory_add",
    "kani_tts_memory_search",
    "kani_tts_get_info",
]

if _KANI_TTS_AVAILABLE:
    _logger.info("Kani-TTS adapter configured")
else:
    _logger.debug("Kani-TTS adapter not configured")
