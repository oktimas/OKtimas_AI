"""PiDeck integration for OKTIMAS.

PiDeck (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ayuayue/PiDeck

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PIDECK_URL',)
_PIDECK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PIDECK_ENDPOINT = _val
        break
_PIDECK_AVAILABLE = bool(_PIDECK_ENDPOINT)
_PIDECK_IMPORT_ERROR = None if _PIDECK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PiDeck adapter"
)


_logger = logging.getLogger("oktimas.pideck")


def is_pideck_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PIDECK_AVAILABLE


def pideck_memory_add(text: str, namespace: str = "pideck") -> str:
    """Store a note in the OKTIMAS memory layer under the PiDeck namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pideck_memory_search(query: str, namespace: str = "pideck", k: int = 3) -> list:
    """Search OKTIMAS memory for PiDeck notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pideck_get_info() -> dict:
    """Return PiDeck integration info for discovery/registry."""
    return {
        "name": "PiDeck",
        "repo": "https://github.com/ayuayue/PiDeck",
        "license": "unverified",
        "kind": "adapter",
        "available": _PIDECK_AVAILABLE,
        "load_error": _PIDECK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pideck_available",
            "pideck_memory_add",
            "pideck_memory_search",
        ],
    }


__all__ = [
    "is_pideck_available",
    "pideck_memory_add",
    "pideck_memory_search",
    "pideck_get_info",
]

if _PIDECK_AVAILABLE:
    _logger.info("PiDeck adapter configured")
else:
    _logger.debug("PiDeck adapter not configured")
