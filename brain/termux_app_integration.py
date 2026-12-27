"""termux-app integration for OKTIMAS.

termux-app (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/termux/termux-app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TERMUX_APP_URL',)
_TERMUX_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TERMUX_APP_ENDPOINT = _val
        break
_TERMUX_APP_AVAILABLE = bool(_TERMUX_APP_ENDPOINT)
_TERMUX_APP_IMPORT_ERROR = None if _TERMUX_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the termux-app adapter"
)


_logger = logging.getLogger("oktimas.termux_app")


def is_termux_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TERMUX_APP_AVAILABLE


def termux_app_memory_add(text: str, namespace: str = "termux_app") -> str:
    """Store a note in the OKTIMAS memory layer under the termux-app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def termux_app_memory_search(query: str, namespace: str = "termux_app", k: int = 3) -> list:
    """Search OKTIMAS memory for termux-app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def termux_app_get_info() -> dict:
    """Return termux-app integration info for discovery/registry."""
    return {
        "name": "termux-app",
        "repo": "https://github.com/termux/termux-app",
        "license": "unverified",
        "kind": "adapter",
        "available": _TERMUX_APP_AVAILABLE,
        "load_error": _TERMUX_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_termux_app_available",
            "termux_app_memory_add",
            "termux_app_memory_search",
        ],
    }


__all__ = [
    "is_termux_app_available",
    "termux_app_memory_add",
    "termux_app_memory_search",
    "termux_app_get_info",
]

if _TERMUX_APP_AVAILABLE:
    _logger.info("termux-app adapter configured")
else:
    _logger.debug("termux-app adapter not configured")
