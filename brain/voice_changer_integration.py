"""Voice Changer integration for OKTIMAS.

Voice Changer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/w-okada/voice-changer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOICE_CHANGER_URL',)
_VOICE_CHANGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOICE_CHANGER_ENDPOINT = _val
        break
_VOICE_CHANGER_AVAILABLE = bool(_VOICE_CHANGER_ENDPOINT)
_VOICE_CHANGER_IMPORT_ERROR = None if _VOICE_CHANGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Voice Changer adapter"
)


_logger = logging.getLogger("oktimas.voice_changer")


def is_voice_changer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOICE_CHANGER_AVAILABLE


def voice_changer_memory_add(text: str, namespace: str = "voice_changer") -> str:
    """Store a note in the OKTIMAS memory layer under the Voice Changer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def voice_changer_memory_search(query: str, namespace: str = "voice_changer", k: int = 3) -> list:
    """Search OKTIMAS memory for Voice Changer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def voice_changer_get_info() -> dict:
    """Return Voice Changer integration info for discovery/registry."""
    return {
        "name": "Voice Changer",
        "repo": "https://github.com/w-okada/voice-changer",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOICE_CHANGER_AVAILABLE,
        "load_error": _VOICE_CHANGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_voice_changer_available",
            "voice_changer_memory_add",
            "voice_changer_memory_search",
        ],
    }


__all__ = [
    "is_voice_changer_available",
    "voice_changer_memory_add",
    "voice_changer_memory_search",
    "voice_changer_get_info",
]

if _VOICE_CHANGER_AVAILABLE:
    _logger.info("Voice Changer adapter configured")
else:
    _logger.debug("Voice Changer adapter not configured")
