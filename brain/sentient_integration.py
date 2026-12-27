"""Sentient integration for OKTIMAS.

Sentient (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/existence-master/Sentient

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SENTIENT_URL',)
_SENTIENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SENTIENT_ENDPOINT = _val
        break
_SENTIENT_AVAILABLE = bool(_SENTIENT_ENDPOINT)
_SENTIENT_IMPORT_ERROR = None if _SENTIENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sentient adapter"
)


_logger = logging.getLogger("oktimas.sentient")


def is_sentient_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SENTIENT_AVAILABLE


def sentient_memory_add(text: str, namespace: str = "sentient") -> str:
    """Store a note in the OKTIMAS memory layer under the Sentient namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sentient_memory_search(query: str, namespace: str = "sentient", k: int = 3) -> list:
    """Search OKTIMAS memory for Sentient notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sentient_get_info() -> dict:
    """Return Sentient integration info for discovery/registry."""
    return {
        "name": "Sentient",
        "repo": "https://github.com/existence-master/Sentient",
        "license": "unverified",
        "kind": "adapter",
        "available": _SENTIENT_AVAILABLE,
        "load_error": _SENTIENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sentient_available",
            "sentient_memory_add",
            "sentient_memory_search",
        ],
    }


__all__ = [
    "is_sentient_available",
    "sentient_memory_add",
    "sentient_memory_search",
    "sentient_get_info",
]

if _SENTIENT_AVAILABLE:
    _logger.info("Sentient adapter configured")
else:
    _logger.debug("Sentient adapter not configured")
