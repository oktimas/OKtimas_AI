"""go-music-dl integration for OKTIMAS.

go-music-dl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/guohuiyuan/go-music-dl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GO_MUSIC_DL_URL',)
_GO_MUSIC_DL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO_MUSIC_DL_ENDPOINT = _val
        break
_GO_MUSIC_DL_AVAILABLE = bool(_GO_MUSIC_DL_ENDPOINT)
_GO_MUSIC_DL_IMPORT_ERROR = None if _GO_MUSIC_DL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the go-music-dl adapter"
)


_logger = logging.getLogger("oktimas.go_music_dl")


def is_go_music_dl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO_MUSIC_DL_AVAILABLE


def go_music_dl_memory_add(text: str, namespace: str = "go_music_dl") -> str:
    """Store a note in the OKTIMAS memory layer under the go-music-dl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go_music_dl_memory_search(query: str, namespace: str = "go_music_dl", k: int = 3) -> list:
    """Search OKTIMAS memory for go-music-dl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go_music_dl_get_info() -> dict:
    """Return go-music-dl integration info for discovery/registry."""
    return {
        "name": "go-music-dl",
        "repo": "https://github.com/guohuiyuan/go-music-dl",
        "license": "unverified",
        "kind": "adapter",
        "available": _GO_MUSIC_DL_AVAILABLE,
        "load_error": _GO_MUSIC_DL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go_music_dl_available",
            "go_music_dl_memory_add",
            "go_music_dl_memory_search",
        ],
    }


__all__ = [
    "is_go_music_dl_available",
    "go_music_dl_memory_add",
    "go_music_dl_memory_search",
    "go_music_dl_get_info",
]

if _GO_MUSIC_DL_AVAILABLE:
    _logger.info("go-music-dl adapter configured")
else:
    _logger.debug("go-music-dl adapter not configured")
