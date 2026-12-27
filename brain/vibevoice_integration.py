"""VibeVoice integration for OKTIMAS.

VibeVoice (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/vibevoice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIBEVOICE_URL',)
_VIBEVOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIBEVOICE_ENDPOINT = _val
        break
_VIBEVOICE_AVAILABLE = bool(_VIBEVOICE_ENDPOINT)
_VIBEVOICE_IMPORT_ERROR = None if _VIBEVOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VibeVoice adapter"
)


_logger = logging.getLogger("oktimas.vibevoice")


def is_vibevoice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIBEVOICE_AVAILABLE


def vibevoice_memory_add(text: str, namespace: str = "vibevoice") -> str:
    """Store a note in the OKTIMAS memory layer under the VibeVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vibevoice_memory_search(query: str, namespace: str = "vibevoice", k: int = 3) -> list:
    """Search OKTIMAS memory for VibeVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vibevoice_get_info() -> dict:
    """Return VibeVoice integration info for discovery/registry."""
    return {
        "name": "VibeVoice",
        "repo": "https://github.com/microsoft/vibevoice",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIBEVOICE_AVAILABLE,
        "load_error": _VIBEVOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vibevoice_available",
            "vibevoice_memory_add",
            "vibevoice_memory_search",
        ],
    }


__all__ = [
    "is_vibevoice_available",
    "vibevoice_memory_add",
    "vibevoice_memory_search",
    "vibevoice_get_info",
]

if _VIBEVOICE_AVAILABLE:
    _logger.info("VibeVoice adapter configured")
else:
    _logger.debug("VibeVoice adapter not configured")
