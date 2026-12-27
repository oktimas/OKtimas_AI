"""firebase/firepad integration for OKTIMAS.

firebase/firepad (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firebase/firepad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIREBASE_FIREPAD_URL',)
_FIREBASE_FIREPAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIREBASE_FIREPAD_ENDPOINT = _val
        break
_FIREBASE_FIREPAD_AVAILABLE = bool(_FIREBASE_FIREPAD_ENDPOINT)
_FIREBASE_FIREPAD_IMPORT_ERROR = None if _FIREBASE_FIREPAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firebase/firepad adapter"
)


_logger = logging.getLogger("oktimas.firebase_firepad")


def is_firebase_firepad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIREBASE_FIREPAD_AVAILABLE


def firebase_firepad_memory_add(text: str, namespace: str = "firebase_firepad") -> str:
    """Store a note in the OKTIMAS memory layer under the firebase/firepad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firebase_firepad_memory_search(query: str, namespace: str = "firebase_firepad", k: int = 3) -> list:
    """Search OKTIMAS memory for firebase/firepad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firebase_firepad_get_info() -> dict:
    """Return firebase/firepad integration info for discovery/registry."""
    return {
        "name": "firebase/firepad",
        "repo": "https://github.com/firebase/firepad",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIREBASE_FIREPAD_AVAILABLE,
        "load_error": _FIREBASE_FIREPAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firebase_firepad_available",
            "firebase_firepad_memory_add",
            "firebase_firepad_memory_search",
        ],
    }


__all__ = [
    "is_firebase_firepad_available",
    "firebase_firepad_memory_add",
    "firebase_firepad_memory_search",
    "firebase_firepad_get_info",
]

if _FIREBASE_FIREPAD_AVAILABLE:
    _logger.info("firebase/firepad adapter configured")
else:
    _logger.debug("firebase/firepad adapter not configured")
