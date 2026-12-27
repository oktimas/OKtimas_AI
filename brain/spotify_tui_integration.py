"""spotify-tui integration for OKTIMAS.

spotify-tui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Rigellute/spotify-tui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPOTIFY_TUI_URL',)
_SPOTIFY_TUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPOTIFY_TUI_ENDPOINT = _val
        break
_SPOTIFY_TUI_AVAILABLE = bool(_SPOTIFY_TUI_ENDPOINT)
_SPOTIFY_TUI_IMPORT_ERROR = None if _SPOTIFY_TUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spotify-tui adapter"
)


_logger = logging.getLogger("oktimas.spotify_tui")


def is_spotify_tui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPOTIFY_TUI_AVAILABLE


def spotify_tui_memory_add(text: str, namespace: str = "spotify_tui") -> str:
    """Store a note in the OKTIMAS memory layer under the spotify-tui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spotify_tui_memory_search(query: str, namespace: str = "spotify_tui", k: int = 3) -> list:
    """Search OKTIMAS memory for spotify-tui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spotify_tui_get_info() -> dict:
    """Return spotify-tui integration info for discovery/registry."""
    return {
        "name": "spotify-tui",
        "repo": "https://github.com/Rigellute/spotify-tui",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPOTIFY_TUI_AVAILABLE,
        "load_error": _SPOTIFY_TUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spotify_tui_available",
            "spotify_tui_memory_add",
            "spotify_tui_memory_search",
        ],
    }


__all__ = [
    "is_spotify_tui_available",
    "spotify_tui_memory_add",
    "spotify_tui_memory_search",
    "spotify_tui_get_info",
]

if _SPOTIFY_TUI_AVAILABLE:
    _logger.info("spotify-tui adapter configured")
else:
    _logger.debug("spotify-tui adapter not configured")
