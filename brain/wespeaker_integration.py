"""WeSpeaker integration for OKTIMAS.

WeSpeaker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wenet-e2e/wespeaker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WESPEAKER_URL',)
_WESPEAKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WESPEAKER_ENDPOINT = _val
        break
_WESPEAKER_AVAILABLE = bool(_WESPEAKER_ENDPOINT)
_WESPEAKER_IMPORT_ERROR = None if _WESPEAKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WeSpeaker adapter"
)


_logger = logging.getLogger("oktimas.wespeaker")


def is_wespeaker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WESPEAKER_AVAILABLE


def wespeaker_memory_add(text: str, namespace: str = "wespeaker") -> str:
    """Store a note in the OKTIMAS memory layer under the WeSpeaker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wespeaker_memory_search(query: str, namespace: str = "wespeaker", k: int = 3) -> list:
    """Search OKTIMAS memory for WeSpeaker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wespeaker_get_info() -> dict:
    """Return WeSpeaker integration info for discovery/registry."""
    return {
        "name": "WeSpeaker",
        "repo": "https://github.com/wenet-e2e/wespeaker",
        "license": "unverified",
        "kind": "adapter",
        "available": _WESPEAKER_AVAILABLE,
        "load_error": _WESPEAKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wespeaker_available",
            "wespeaker_memory_add",
            "wespeaker_memory_search",
        ],
    }


__all__ = [
    "is_wespeaker_available",
    "wespeaker_memory_add",
    "wespeaker_memory_search",
    "wespeaker_get_info",
]

if _WESPEAKER_AVAILABLE:
    _logger.info("WeSpeaker adapter configured")
else:
    _logger.debug("WeSpeaker adapter not configured")
