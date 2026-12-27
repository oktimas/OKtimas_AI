"""MeloTTS integration for OKTIMAS.

MeloTTS (unverified) [190] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/myshell-ai/MeloTTS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MELOTTS_URL',)
_MELOTTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MELOTTS_ENDPOINT = _val
        break
_MELOTTS_AVAILABLE = bool(_MELOTTS_ENDPOINT)
_MELOTTS_IMPORT_ERROR = None if _MELOTTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MeloTTS adapter"
)


_logger = logging.getLogger("oktimas.melotts")


def is_melotts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MELOTTS_AVAILABLE


def melotts_memory_add(text: str, namespace: str = "melotts") -> str:
    """Store a note in the OKTIMAS memory layer under the MeloTTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def melotts_memory_search(query: str, namespace: str = "melotts", k: int = 3) -> list:
    """Search OKTIMAS memory for MeloTTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def melotts_get_info() -> dict:
    """Return MeloTTS integration info for discovery/registry."""
    return {
        "name": "MeloTTS",
        "repo": "https://github.com/myshell-ai/MeloTTS",
        "license": "unverified",
        "kind": "adapter",
        "available": _MELOTTS_AVAILABLE,
        "load_error": _MELOTTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_melotts_available",
            "melotts_memory_add",
            "melotts_memory_search",
        ],
    }


__all__ = [
    "is_melotts_available",
    "melotts_memory_add",
    "melotts_memory_search",
    "melotts_get_info",
]

if _MELOTTS_AVAILABLE:
    _logger.info("MeloTTS adapter configured")
else:
    _logger.debug("MeloTTS adapter not configured")
