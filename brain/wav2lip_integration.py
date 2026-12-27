"""Rudrabha/Wav2Lip integration for OKTIMAS.

Rudrabha/Wav2Lip (unverified) [1638] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Rudrabha/Wav2Lip

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAV2LIP_URL',)
_WAV2LIP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAV2LIP_ENDPOINT = _val
        break
_WAV2LIP_AVAILABLE = bool(_WAV2LIP_ENDPOINT)
_WAV2LIP_IMPORT_ERROR = None if _WAV2LIP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rudrabha/Wav2Lip adapter"
)


_logger = logging.getLogger("oktimas.wav2lip")


def is_wav2lip_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAV2LIP_AVAILABLE


def wav2lip_memory_add(text: str, namespace: str = "wav2lip") -> str:
    """Store a note in the OKTIMAS memory layer under the Rudrabha/Wav2Lip namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wav2lip_memory_search(query: str, namespace: str = "wav2lip", k: int = 3) -> list:
    """Search OKTIMAS memory for Rudrabha/Wav2Lip notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wav2lip_get_info() -> dict:
    """Return Rudrabha/Wav2Lip integration info for discovery/registry."""
    return {
        "name": "Rudrabha/Wav2Lip",
        "repo": "https://github.com/Rudrabha/Wav2Lip",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAV2LIP_AVAILABLE,
        "load_error": _WAV2LIP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wav2lip_available",
            "wav2lip_memory_add",
            "wav2lip_memory_search",
        ],
    }


__all__ = [
    "is_wav2lip_available",
    "wav2lip_memory_add",
    "wav2lip_memory_search",
    "wav2lip_get_info",
]

if _WAV2LIP_AVAILABLE:
    _logger.info("Rudrabha/Wav2Lip adapter configured")
else:
    _logger.debug("Rudrabha/Wav2Lip adapter not configured")
