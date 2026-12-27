"""macro integration for OKTIMAS.

macro (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/macro-inc/macro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MACRO_URL',)
_MACRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MACRO_ENDPOINT = _val
        break
_MACRO_AVAILABLE = bool(_MACRO_ENDPOINT)
_MACRO_IMPORT_ERROR = None if _MACRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the macro adapter"
)


_logger = logging.getLogger("oktimas.macro")


def is_macro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MACRO_AVAILABLE


def macro_memory_add(text: str, namespace: str = "macro") -> str:
    """Store a note in the OKTIMAS memory layer under the macro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def macro_memory_search(query: str, namespace: str = "macro", k: int = 3) -> list:
    """Search OKTIMAS memory for macro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def macro_get_info() -> dict:
    """Return macro integration info for discovery/registry."""
    return {
        "name": "macro",
        "repo": "https://github.com/macro-inc/macro",
        "license": "unverified",
        "kind": "adapter",
        "available": _MACRO_AVAILABLE,
        "load_error": _MACRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_macro_available",
            "macro_memory_add",
            "macro_memory_search",
        ],
    }


__all__ = [
    "is_macro_available",
    "macro_memory_add",
    "macro_memory_search",
    "macro_get_info",
]

if _MACRO_AVAILABLE:
    _logger.info("macro adapter configured")
else:
    _logger.debug("macro adapter not configured")
