"""Distil-Whisper integration for OKTIMAS.

Distil-Whisper (unverified) [194] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/distil-whisper

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DISTIL_WHISPER_URL',)
_DISTIL_WHISPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DISTIL_WHISPER_ENDPOINT = _val
        break
_DISTIL_WHISPER_AVAILABLE = bool(_DISTIL_WHISPER_ENDPOINT)
_DISTIL_WHISPER_IMPORT_ERROR = None if _DISTIL_WHISPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Distil-Whisper adapter"
)


_logger = logging.getLogger("oktimas.distil_whisper")


def is_distil_whisper_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DISTIL_WHISPER_AVAILABLE


def distil_whisper_memory_add(text: str, namespace: str = "distil_whisper") -> str:
    """Store a note in the OKTIMAS memory layer under the Distil-Whisper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def distil_whisper_memory_search(query: str, namespace: str = "distil_whisper", k: int = 3) -> list:
    """Search OKTIMAS memory for Distil-Whisper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def distil_whisper_get_info() -> dict:
    """Return Distil-Whisper integration info for discovery/registry."""
    return {
        "name": "Distil-Whisper",
        "repo": "https://github.com/huggingface/distil-whisper",
        "license": "unverified",
        "kind": "adapter",
        "available": _DISTIL_WHISPER_AVAILABLE,
        "load_error": _DISTIL_WHISPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_distil_whisper_available",
            "distil_whisper_memory_add",
            "distil_whisper_memory_search",
        ],
    }


__all__ = [
    "is_distil_whisper_available",
    "distil_whisper_memory_add",
    "distil_whisper_memory_search",
    "distil_whisper_get_info",
]

if _DISTIL_WHISPER_AVAILABLE:
    _logger.info("Distil-Whisper adapter configured")
else:
    _logger.debug("Distil-Whisper adapter not configured")
