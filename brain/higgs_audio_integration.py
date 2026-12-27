"""Higgs Audio integration for OKTIMAS.

Higgs Audio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/boson-ai/higgs-audio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIGGS_AUDIO_URL',)
_HIGGS_AUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIGGS_AUDIO_ENDPOINT = _val
        break
_HIGGS_AUDIO_AVAILABLE = bool(_HIGGS_AUDIO_ENDPOINT)
_HIGGS_AUDIO_IMPORT_ERROR = None if _HIGGS_AUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Higgs Audio adapter"
)


_logger = logging.getLogger("oktimas.higgs_audio")


def is_higgs_audio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIGGS_AUDIO_AVAILABLE


def higgs_audio_memory_add(text: str, namespace: str = "higgs_audio") -> str:
    """Store a note in the OKTIMAS memory layer under the Higgs Audio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def higgs_audio_memory_search(query: str, namespace: str = "higgs_audio", k: int = 3) -> list:
    """Search OKTIMAS memory for Higgs Audio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def higgs_audio_get_info() -> dict:
    """Return Higgs Audio integration info for discovery/registry."""
    return {
        "name": "Higgs Audio",
        "repo": "https://github.com/boson-ai/higgs-audio",
        "license": "unverified",
        "kind": "adapter",
        "available": _HIGGS_AUDIO_AVAILABLE,
        "load_error": _HIGGS_AUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_higgs_audio_available",
            "higgs_audio_memory_add",
            "higgs_audio_memory_search",
        ],
    }


__all__ = [
    "is_higgs_audio_available",
    "higgs_audio_memory_add",
    "higgs_audio_memory_search",
    "higgs_audio_get_info",
]

if _HIGGS_AUDIO_AVAILABLE:
    _logger.info("Higgs Audio adapter configured")
else:
    _logger.debug("Higgs Audio adapter not configured")
