"""TracksApp/tracks integration for OKTIMAS.

TracksApp/tracks (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TracksApp/tracks

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRACKSAPP_TRACKS_URL',)
_TRACKSAPP_TRACKS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRACKSAPP_TRACKS_ENDPOINT = _val
        break
_TRACKSAPP_TRACKS_AVAILABLE = bool(_TRACKSAPP_TRACKS_ENDPOINT)
_TRACKSAPP_TRACKS_IMPORT_ERROR = None if _TRACKSAPP_TRACKS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TracksApp/tracks adapter"
)


_logger = logging.getLogger("oktimas.tracksapp_tracks")


def is_tracksapp_tracks_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRACKSAPP_TRACKS_AVAILABLE


def tracksapp_tracks_memory_add(text: str, namespace: str = "tracksapp_tracks") -> str:
    """Store a note in the OKTIMAS memory layer under the TracksApp/tracks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tracksapp_tracks_memory_search(query: str, namespace: str = "tracksapp_tracks", k: int = 3) -> list:
    """Search OKTIMAS memory for TracksApp/tracks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tracksapp_tracks_get_info() -> dict:
    """Return TracksApp/tracks integration info for discovery/registry."""
    return {
        "name": "TracksApp/tracks",
        "repo": "https://github.com/TracksApp/tracks",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRACKSAPP_TRACKS_AVAILABLE,
        "load_error": _TRACKSAPP_TRACKS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tracksapp_tracks_available",
            "tracksapp_tracks_memory_add",
            "tracksapp_tracks_memory_search",
        ],
    }


__all__ = [
    "is_tracksapp_tracks_available",
    "tracksapp_tracks_memory_add",
    "tracksapp_tracks_memory_search",
    "tracksapp_tracks_get_info",
]

if _TRACKSAPP_TRACKS_AVAILABLE:
    _logger.info("TracksApp/tracks adapter configured")
else:
    _logger.debug("TracksApp/tracks adapter not configured")
