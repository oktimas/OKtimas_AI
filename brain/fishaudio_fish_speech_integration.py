"""fish-speech integration for OKTIMAS.

fish-speech (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fishaudio/fish-speech

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FISHAUDIO_FISH_SPEECH_URL',)
_FISHAUDIO_FISH_SPEECH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FISHAUDIO_FISH_SPEECH_ENDPOINT = _val
        break
_FISHAUDIO_FISH_SPEECH_AVAILABLE = bool(_FISHAUDIO_FISH_SPEECH_ENDPOINT)
_FISHAUDIO_FISH_SPEECH_IMPORT_ERROR = None if _FISHAUDIO_FISH_SPEECH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fish-speech adapter"
)


_logger = logging.getLogger("oktimas.fishaudio_fish_speech")


def is_fishaudio_fish_speech_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FISHAUDIO_FISH_SPEECH_AVAILABLE


def fishaudio_fish_speech_memory_add(text: str, namespace: str = "fishaudio_fish_speech") -> str:
    """Store a note in the OKTIMAS memory layer under the fish-speech namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fishaudio_fish_speech_memory_search(query: str, namespace: str = "fishaudio_fish_speech", k: int = 3) -> list:
    """Search OKTIMAS memory for fish-speech notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fishaudio_fish_speech_get_info() -> dict:
    """Return fish-speech integration info for discovery/registry."""
    return {
        "name": "fish-speech",
        "repo": "https://github.com/fishaudio/fish-speech",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _FISHAUDIO_FISH_SPEECH_AVAILABLE,
        "load_error": _FISHAUDIO_FISH_SPEECH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fishaudio_fish_speech_available",
            "fishaudio_fish_speech_memory_add",
            "fishaudio_fish_speech_memory_search",
        ],
    }


__all__ = [
    "is_fishaudio_fish_speech_available",
    "fishaudio_fish_speech_memory_add",
    "fishaudio_fish_speech_memory_search",
    "fishaudio_fish_speech_get_info",
]

if _FISHAUDIO_FISH_SPEECH_AVAILABLE:
    _logger.info("fish-speech adapter configured")
else:
    _logger.debug("fish-speech adapter not configured")
