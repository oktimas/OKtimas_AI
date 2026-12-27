"""speech-to-speech integration for OKTIMAS.

speech-to-speech (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/speech-to-speech

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPEECH_TO_SPEECH_URL',)
_SPEECH_TO_SPEECH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPEECH_TO_SPEECH_ENDPOINT = _val
        break
_SPEECH_TO_SPEECH_AVAILABLE = bool(_SPEECH_TO_SPEECH_ENDPOINT)
_SPEECH_TO_SPEECH_IMPORT_ERROR = None if _SPEECH_TO_SPEECH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the speech-to-speech adapter"
)


_logger = logging.getLogger("oktimas.speech_to_speech")


def is_speech_to_speech_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPEECH_TO_SPEECH_AVAILABLE


def speech_to_speech_memory_add(text: str, namespace: str = "speech_to_speech") -> str:
    """Store a note in the OKTIMAS memory layer under the speech-to-speech namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def speech_to_speech_memory_search(query: str, namespace: str = "speech_to_speech", k: int = 3) -> list:
    """Search OKTIMAS memory for speech-to-speech notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def speech_to_speech_get_info() -> dict:
    """Return speech-to-speech integration info for discovery/registry."""
    return {
        "name": "speech-to-speech",
        "repo": "https://github.com/huggingface/speech-to-speech",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPEECH_TO_SPEECH_AVAILABLE,
        "load_error": _SPEECH_TO_SPEECH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_speech_to_speech_available",
            "speech_to_speech_memory_add",
            "speech_to_speech_memory_search",
        ],
    }


__all__ = [
    "is_speech_to_speech_available",
    "speech_to_speech_memory_add",
    "speech_to_speech_memory_search",
    "speech_to_speech_get_info",
]

if _SPEECH_TO_SPEECH_AVAILABLE:
    _logger.info("speech-to-speech adapter configured")
else:
    _logger.debug("speech-to-speech adapter not configured")
