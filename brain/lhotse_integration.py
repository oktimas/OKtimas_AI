"""Lhotse integration for OKTIMAS.

Lhotse (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lhotse-speech/lhotse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LHOTSE_URL',)
_LHOTSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LHOTSE_ENDPOINT = _val
        break
_LHOTSE_AVAILABLE = bool(_LHOTSE_ENDPOINT)
_LHOTSE_IMPORT_ERROR = None if _LHOTSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lhotse adapter"
)


_logger = logging.getLogger("oktimas.lhotse")


def is_lhotse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LHOTSE_AVAILABLE


def lhotse_memory_add(text: str, namespace: str = "lhotse") -> str:
    """Store a note in the OKTIMAS memory layer under the Lhotse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lhotse_memory_search(query: str, namespace: str = "lhotse", k: int = 3) -> list:
    """Search OKTIMAS memory for Lhotse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lhotse_get_info() -> dict:
    """Return Lhotse integration info for discovery/registry."""
    return {
        "name": "Lhotse",
        "repo": "https://github.com/lhotse-speech/lhotse",
        "license": "unverified",
        "kind": "adapter",
        "available": _LHOTSE_AVAILABLE,
        "load_error": _LHOTSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lhotse_available",
            "lhotse_memory_add",
            "lhotse_memory_search",
        ],
    }


__all__ = [
    "is_lhotse_available",
    "lhotse_memory_add",
    "lhotse_memory_search",
    "lhotse_get_info",
]

if _LHOTSE_AVAILABLE:
    _logger.info("Lhotse adapter configured")
else:
    _logger.debug("Lhotse adapter not configured")
