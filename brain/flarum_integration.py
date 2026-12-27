"""Flarum integration for OKTIMAS.

Flarum (unverified) [757] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/flarum/flarum

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FLARUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLARUM_ENDPOINT = _val
        break
_FLARUM_AVAILABLE = bool(_FLARUM_ENDPOINT)
_FLARUM_IMPORT_ERROR = None if _FLARUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Flarum adapter"
)


_logger = logging.getLogger("oktimas.flarum")


def is_flarum_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLARUM_AVAILABLE


def flarum_memory_add(text: str, namespace: str = "flarum") -> str:
    """Store a note in the OKTIMAS memory layer under the Flarum namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flarum_memory_search(query: str, namespace: str = "flarum", k: int = 3) -> list:
    """Search OKTIMAS memory for Flarum notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flarum_get_info() -> dict:
    """Return Flarum integration info for discovery/registry."""
    return {
        "name": "Flarum",
        "repo": "https://github.com/flarum/flarum",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLARUM_AVAILABLE,
        "load_error": _FLARUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flarum_available",
            "flarum_memory_add",
            "flarum_memory_search",
        ],
    }


__all__ = [
    "is_flarum_available",
    "flarum_memory_add",
    "flarum_memory_search",
    "flarum_get_info",
]

if _FLARUM_AVAILABLE:
    _logger.info("Flarum adapter configured")
else:
    _logger.debug("Flarum adapter not configured")
