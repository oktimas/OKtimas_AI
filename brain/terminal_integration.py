"""terminal integration for OKTIMAS.

terminal (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/terminal

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TERMINAL_URL',)
_TERMINAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TERMINAL_ENDPOINT = _val
        break
_TERMINAL_AVAILABLE = bool(_TERMINAL_ENDPOINT)
_TERMINAL_IMPORT_ERROR = None if _TERMINAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the terminal adapter"
)


_logger = logging.getLogger("oktimas.terminal")


def is_terminal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TERMINAL_AVAILABLE


def terminal_memory_add(text: str, namespace: str = "terminal") -> str:
    """Store a note in the OKTIMAS memory layer under the terminal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def terminal_memory_search(query: str, namespace: str = "terminal", k: int = 3) -> list:
    """Search OKTIMAS memory for terminal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def terminal_get_info() -> dict:
    """Return terminal integration info for discovery/registry."""
    return {
        "name": "terminal",
        "repo": "https://github.com/microsoft/terminal",
        "license": "unverified",
        "kind": "adapter",
        "available": _TERMINAL_AVAILABLE,
        "load_error": _TERMINAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_terminal_available",
            "terminal_memory_add",
            "terminal_memory_search",
        ],
    }


__all__ = [
    "is_terminal_available",
    "terminal_memory_add",
    "terminal_memory_search",
    "terminal_get_info",
]

if _TERMINAL_AVAILABLE:
    _logger.info("terminal adapter configured")
else:
    _logger.debug("terminal adapter not configured")
