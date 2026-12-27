"""alacritty integration for OKTIMAS.

alacritty (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alacritty/alacritty

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALACRITTY_URL',)
_ALACRITTY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALACRITTY_ENDPOINT = _val
        break
_ALACRITTY_AVAILABLE = bool(_ALACRITTY_ENDPOINT)
_ALACRITTY_IMPORT_ERROR = None if _ALACRITTY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the alacritty adapter"
)


_logger = logging.getLogger("oktimas.alacritty")


def is_alacritty_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALACRITTY_AVAILABLE


def alacritty_memory_add(text: str, namespace: str = "alacritty") -> str:
    """Store a note in the OKTIMAS memory layer under the alacritty namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alacritty_memory_search(query: str, namespace: str = "alacritty", k: int = 3) -> list:
    """Search OKTIMAS memory for alacritty notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alacritty_get_info() -> dict:
    """Return alacritty integration info for discovery/registry."""
    return {
        "name": "alacritty",
        "repo": "https://github.com/alacritty/alacritty",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALACRITTY_AVAILABLE,
        "load_error": _ALACRITTY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_alacritty_available",
            "alacritty_memory_add",
            "alacritty_memory_search",
        ],
    }


__all__ = [
    "is_alacritty_available",
    "alacritty_memory_add",
    "alacritty_memory_search",
    "alacritty_get_info",
]

if _ALACRITTY_AVAILABLE:
    _logger.info("alacritty adapter configured")
else:
    _logger.debug("alacritty adapter not configured")
