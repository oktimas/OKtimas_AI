"""kitty integration for OKTIMAS.

kitty (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kovidgoyal/kitty

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KITTY_URL',)
_KITTY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KITTY_ENDPOINT = _val
        break
_KITTY_AVAILABLE = bool(_KITTY_ENDPOINT)
_KITTY_IMPORT_ERROR = None if _KITTY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kitty adapter"
)


_logger = logging.getLogger("oktimas.kitty")


def is_kitty_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KITTY_AVAILABLE


def kitty_memory_add(text: str, namespace: str = "kitty") -> str:
    """Store a note in the OKTIMAS memory layer under the kitty namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kitty_memory_search(query: str, namespace: str = "kitty", k: int = 3) -> list:
    """Search OKTIMAS memory for kitty notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kitty_get_info() -> dict:
    """Return kitty integration info for discovery/registry."""
    return {
        "name": "kitty",
        "repo": "https://github.com/kovidgoyal/kitty",
        "license": "unverified",
        "kind": "adapter",
        "available": _KITTY_AVAILABLE,
        "load_error": _KITTY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kitty_available",
            "kitty_memory_add",
            "kitty_memory_search",
        ],
    }


__all__ = [
    "is_kitty_available",
    "kitty_memory_add",
    "kitty_memory_search",
    "kitty_get_info",
]

if _KITTY_AVAILABLE:
    _logger.info("kitty adapter configured")
else:
    _logger.debug("kitty adapter not configured")
