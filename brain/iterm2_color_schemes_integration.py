"""iTerm2-Color-Schemes integration for OKTIMAS.

iTerm2-Color-Schemes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mbadolato/iTerm2-Color-Schemes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ITERM2_COLOR_SCHEMES_URL',)
_ITERM2_COLOR_SCHEMES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ITERM2_COLOR_SCHEMES_ENDPOINT = _val
        break
_ITERM2_COLOR_SCHEMES_AVAILABLE = bool(_ITERM2_COLOR_SCHEMES_ENDPOINT)
_ITERM2_COLOR_SCHEMES_IMPORT_ERROR = None if _ITERM2_COLOR_SCHEMES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iTerm2-Color-Schemes adapter"
)


_logger = logging.getLogger("oktimas.iterm2_color_schemes")


def is_iterm2_color_schemes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ITERM2_COLOR_SCHEMES_AVAILABLE


def iterm2_color_schemes_memory_add(text: str, namespace: str = "iterm2_color_schemes") -> str:
    """Store a note in the OKTIMAS memory layer under the iTerm2-Color-Schemes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def iterm2_color_schemes_memory_search(query: str, namespace: str = "iterm2_color_schemes", k: int = 3) -> list:
    """Search OKTIMAS memory for iTerm2-Color-Schemes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def iterm2_color_schemes_get_info() -> dict:
    """Return iTerm2-Color-Schemes integration info for discovery/registry."""
    return {
        "name": "iTerm2-Color-Schemes",
        "repo": "https://github.com/mbadolato/iTerm2-Color-Schemes",
        "license": "unverified",
        "kind": "adapter",
        "available": _ITERM2_COLOR_SCHEMES_AVAILABLE,
        "load_error": _ITERM2_COLOR_SCHEMES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_iterm2_color_schemes_available",
            "iterm2_color_schemes_memory_add",
            "iterm2_color_schemes_memory_search",
        ],
    }


__all__ = [
    "is_iterm2_color_schemes_available",
    "iterm2_color_schemes_memory_add",
    "iterm2_color_schemes_memory_search",
    "iterm2_color_schemes_get_info",
]

if _ITERM2_COLOR_SCHEMES_AVAILABLE:
    _logger.info("iTerm2-Color-Schemes adapter configured")
else:
    _logger.debug("iTerm2-Color-Schemes adapter not configured")
