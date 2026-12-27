"""Quickwit integration for OKTIMAS.

Quickwit (AGPL-3.0) [B251] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/quickwit-oss/quickwit

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QUICKWIT_URL',)
_QUICKWIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QUICKWIT_ENDPOINT = _val
        break
_QUICKWIT_AVAILABLE = bool(_QUICKWIT_ENDPOINT)
_QUICKWIT_IMPORT_ERROR = None if _QUICKWIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Quickwit adapter"
)


_logger = logging.getLogger("oktimas.quickwit")


def is_quickwit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QUICKWIT_AVAILABLE


def quickwit_memory_add(text: str, namespace: str = "quickwit") -> str:
    """Store a note in the OKTIMAS memory layer under the Quickwit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quickwit_memory_search(query: str, namespace: str = "quickwit", k: int = 3) -> list:
    """Search OKTIMAS memory for Quickwit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quickwit_get_info() -> dict:
    """Return Quickwit integration info for discovery/registry."""
    return {
        "name": "Quickwit",
        "repo": "https://github.com/quickwit-oss/quickwit",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _QUICKWIT_AVAILABLE,
        "load_error": _QUICKWIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_quickwit_available",
            "quickwit_memory_add",
            "quickwit_memory_search",
        ],
    }


__all__ = [
    "is_quickwit_available",
    "quickwit_memory_add",
    "quickwit_memory_search",
    "quickwit_get_info",
]

if _QUICKWIT_AVAILABLE:
    _logger.info("Quickwit adapter configured")
else:
    _logger.debug("Quickwit adapter not configured")
