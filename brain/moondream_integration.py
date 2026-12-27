"""Moondream integration for OKTIMAS.

Moondream (unverified) [75] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/m87-labs/moondream

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOONDREAM_URL',)
_MOONDREAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOONDREAM_ENDPOINT = _val
        break
_MOONDREAM_AVAILABLE = bool(_MOONDREAM_ENDPOINT)
_MOONDREAM_IMPORT_ERROR = None if _MOONDREAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Moondream adapter"
)


_logger = logging.getLogger("oktimas.moondream")


def is_moondream_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOONDREAM_AVAILABLE


def moondream_memory_add(text: str, namespace: str = "moondream") -> str:
    """Store a note in the OKTIMAS memory layer under the Moondream namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moondream_memory_search(query: str, namespace: str = "moondream", k: int = 3) -> list:
    """Search OKTIMAS memory for Moondream notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moondream_get_info() -> dict:
    """Return Moondream integration info for discovery/registry."""
    return {
        "name": "Moondream",
        "repo": "https://github.com/m87-labs/moondream",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOONDREAM_AVAILABLE,
        "load_error": _MOONDREAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moondream_available",
            "moondream_memory_add",
            "moondream_memory_search",
        ],
    }


__all__ = [
    "is_moondream_available",
    "moondream_memory_add",
    "moondream_memory_search",
    "moondream_get_info",
]

if _MOONDREAM_AVAILABLE:
    _logger.info("Moondream adapter configured")
else:
    _logger.debug("Moondream adapter not configured")
