"""Koog integration for OKTIMAS.

Koog (unverified) [293] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JetBrains/koog

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOOG_URL',)
_KOOG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOOG_ENDPOINT = _val
        break
_KOOG_AVAILABLE = bool(_KOOG_ENDPOINT)
_KOOG_IMPORT_ERROR = None if _KOOG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Koog adapter"
)


_logger = logging.getLogger("oktimas.koog")


def is_koog_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOOG_AVAILABLE


def koog_memory_add(text: str, namespace: str = "koog") -> str:
    """Store a note in the OKTIMAS memory layer under the Koog namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def koog_memory_search(query: str, namespace: str = "koog", k: int = 3) -> list:
    """Search OKTIMAS memory for Koog notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def koog_get_info() -> dict:
    """Return Koog integration info for discovery/registry."""
    return {
        "name": "Koog",
        "repo": "https://github.com/JetBrains/koog",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOOG_AVAILABLE,
        "load_error": _KOOG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_koog_available",
            "koog_memory_add",
            "koog_memory_search",
        ],
    }


__all__ = [
    "is_koog_available",
    "koog_memory_add",
    "koog_memory_search",
    "koog_get_info",
]

if _KOOG_AVAILABLE:
    _logger.info("Koog adapter configured")
else:
    _logger.debug("Koog adapter not configured")
