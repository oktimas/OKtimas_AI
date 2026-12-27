"""Screetsec/TheFatRat integration for OKTIMAS.

Screetsec/TheFatRat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Screetsec/TheFatRat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCREETSEC_THEFATRAT_URL',)
_SCREETSEC_THEFATRAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCREETSEC_THEFATRAT_ENDPOINT = _val
        break
_SCREETSEC_THEFATRAT_AVAILABLE = bool(_SCREETSEC_THEFATRAT_ENDPOINT)
_SCREETSEC_THEFATRAT_IMPORT_ERROR = None if _SCREETSEC_THEFATRAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Screetsec/TheFatRat adapter"
)


_logger = logging.getLogger("oktimas.screetsec_thefatrat")


def is_screetsec_thefatrat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCREETSEC_THEFATRAT_AVAILABLE


def screetsec_thefatrat_memory_add(text: str, namespace: str = "screetsec_thefatrat") -> str:
    """Store a note in the OKTIMAS memory layer under the Screetsec/TheFatRat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def screetsec_thefatrat_memory_search(query: str, namespace: str = "screetsec_thefatrat", k: int = 3) -> list:
    """Search OKTIMAS memory for Screetsec/TheFatRat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def screetsec_thefatrat_get_info() -> dict:
    """Return Screetsec/TheFatRat integration info for discovery/registry."""
    return {
        "name": "Screetsec/TheFatRat",
        "repo": "https://github.com/Screetsec/TheFatRat",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCREETSEC_THEFATRAT_AVAILABLE,
        "load_error": _SCREETSEC_THEFATRAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_screetsec_thefatrat_available",
            "screetsec_thefatrat_memory_add",
            "screetsec_thefatrat_memory_search",
        ],
    }


__all__ = [
    "is_screetsec_thefatrat_available",
    "screetsec_thefatrat_memory_add",
    "screetsec_thefatrat_memory_search",
    "screetsec_thefatrat_get_info",
]

if _SCREETSEC_THEFATRAT_AVAILABLE:
    _logger.info("Screetsec/TheFatRat adapter configured")
else:
    _logger.debug("Screetsec/TheFatRat adapter not configured")
