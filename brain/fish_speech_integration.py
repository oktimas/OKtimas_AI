"""Fish Speech integration for OKTIMAS.

Fish Speech (unverified) [710] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fishaudio/fish-speech

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FISH_SPEECH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FISH_SPEECH_ENDPOINT = _val
        break
_FISH_SPEECH_AVAILABLE = bool(_FISH_SPEECH_ENDPOINT)
_FISH_SPEECH_IMPORT_ERROR = None if _FISH_SPEECH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Fish Speech adapter"
)


_logger = logging.getLogger("oktimas.fish_speech")


def is_fish_speech_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FISH_SPEECH_AVAILABLE


def fish_speech_memory_add(text: str, namespace: str = "fish_speech") -> str:
    """Store a note in the OKTIMAS memory layer under the Fish Speech namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fish_speech_memory_search(query: str, namespace: str = "fish_speech", k: int = 3) -> list:
    """Search OKTIMAS memory for Fish Speech notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fish_speech_get_info() -> dict:
    """Return Fish Speech integration info for discovery/registry."""
    return {
        "name": "Fish Speech",
        "repo": "https://github.com/fishaudio/fish-speech",
        "license": "unverified",
        "kind": "adapter",
        "available": _FISH_SPEECH_AVAILABLE,
        "load_error": _FISH_SPEECH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fish_speech_available",
            "fish_speech_memory_add",
            "fish_speech_memory_search",
        ],
    }


__all__ = [
    "is_fish_speech_available",
    "fish_speech_memory_add",
    "fish_speech_memory_search",
    "fish_speech_get_info",
]

if _FISH_SPEECH_AVAILABLE:
    _logger.info("Fish Speech adapter configured")
else:
    _logger.debug("Fish Speech adapter not configured")
