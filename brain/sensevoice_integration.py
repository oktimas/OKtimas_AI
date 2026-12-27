"""SenseVoice integration for OKTIMAS.

SenseVoice (unverified) [187] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenAudio/SenseVoice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SENSEVOICE_URL',)
_SENSEVOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SENSEVOICE_ENDPOINT = _val
        break
_SENSEVOICE_AVAILABLE = bool(_SENSEVOICE_ENDPOINT)
_SENSEVOICE_IMPORT_ERROR = None if _SENSEVOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SenseVoice adapter"
)


_logger = logging.getLogger("oktimas.sensevoice")


def is_sensevoice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SENSEVOICE_AVAILABLE


def sensevoice_memory_add(text: str, namespace: str = "sensevoice") -> str:
    """Store a note in the OKTIMAS memory layer under the SenseVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sensevoice_memory_search(query: str, namespace: str = "sensevoice", k: int = 3) -> list:
    """Search OKTIMAS memory for SenseVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sensevoice_get_info() -> dict:
    """Return SenseVoice integration info for discovery/registry."""
    return {
        "name": "SenseVoice",
        "repo": "https://github.com/QwenAudio/SenseVoice",
        "license": "unverified",
        "kind": "adapter",
        "available": _SENSEVOICE_AVAILABLE,
        "load_error": _SENSEVOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sensevoice_available",
            "sensevoice_memory_add",
            "sensevoice_memory_search",
        ],
    }


__all__ = [
    "is_sensevoice_available",
    "sensevoice_memory_add",
    "sensevoice_memory_search",
    "sensevoice_get_info",
]

if _SENSEVOICE_AVAILABLE:
    _logger.info("SenseVoice adapter configured")
else:
    _logger.debug("SenseVoice adapter not configured")
