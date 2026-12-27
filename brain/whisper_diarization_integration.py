"""whisper-diarization integration for OKTIMAS.

whisper-diarization (unverified) [77] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MahmoudAshraf97/whisper-diarization

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WHISPER_DIARIZATION_URL',)
_WHISPER_DIARIZATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WHISPER_DIARIZATION_ENDPOINT = _val
        break
_WHISPER_DIARIZATION_AVAILABLE = bool(_WHISPER_DIARIZATION_ENDPOINT)
_WHISPER_DIARIZATION_IMPORT_ERROR = None if _WHISPER_DIARIZATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the whisper-diarization adapter"
)


_logger = logging.getLogger("oktimas.whisper_diarization")


def is_whisper_diarization_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WHISPER_DIARIZATION_AVAILABLE


def whisper_diarization_memory_add(text: str, namespace: str = "whisper_diarization") -> str:
    """Store a note in the OKTIMAS memory layer under the whisper-diarization namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whisper_diarization_memory_search(query: str, namespace: str = "whisper_diarization", k: int = 3) -> list:
    """Search OKTIMAS memory for whisper-diarization notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whisper_diarization_get_info() -> dict:
    """Return whisper-diarization integration info for discovery/registry."""
    return {
        "name": "whisper-diarization",
        "repo": "https://github.com/MahmoudAshraf97/whisper-diarization",
        "license": "unverified",
        "kind": "adapter",
        "available": _WHISPER_DIARIZATION_AVAILABLE,
        "load_error": _WHISPER_DIARIZATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_whisper_diarization_available",
            "whisper_diarization_memory_add",
            "whisper_diarization_memory_search",
        ],
    }


__all__ = [
    "is_whisper_diarization_available",
    "whisper_diarization_memory_add",
    "whisper_diarization_memory_search",
    "whisper_diarization_get_info",
]

if _WHISPER_DIARIZATION_AVAILABLE:
    _logger.info("whisper-diarization adapter configured")
else:
    _logger.debug("whisper-diarization adapter not configured")
