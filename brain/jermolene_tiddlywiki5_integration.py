"""Jermolene/TiddlyWiki5 integration for OKTIMAS.

Jermolene/TiddlyWiki5 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Jermolene/TiddlyWiki5

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JERMOLENE_TIDDLYWIKI5_URL',)
_JERMOLENE_TIDDLYWIKI5_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JERMOLENE_TIDDLYWIKI5_ENDPOINT = _val
        break
_JERMOLENE_TIDDLYWIKI5_AVAILABLE = bool(_JERMOLENE_TIDDLYWIKI5_ENDPOINT)
_JERMOLENE_TIDDLYWIKI5_IMPORT_ERROR = None if _JERMOLENE_TIDDLYWIKI5_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jermolene/TiddlyWiki5 adapter"
)


_logger = logging.getLogger("oktimas.jermolene_tiddlywiki5")


def is_jermolene_tiddlywiki5_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JERMOLENE_TIDDLYWIKI5_AVAILABLE


def jermolene_tiddlywiki5_memory_add(text: str, namespace: str = "jermolene_tiddlywiki5") -> str:
    """Store a note in the OKTIMAS memory layer under the Jermolene/TiddlyWiki5 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jermolene_tiddlywiki5_memory_search(query: str, namespace: str = "jermolene_tiddlywiki5", k: int = 3) -> list:
    """Search OKTIMAS memory for Jermolene/TiddlyWiki5 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jermolene_tiddlywiki5_get_info() -> dict:
    """Return Jermolene/TiddlyWiki5 integration info for discovery/registry."""
    return {
        "name": "Jermolene/TiddlyWiki5",
        "repo": "https://github.com/Jermolene/TiddlyWiki5",
        "license": "unverified",
        "kind": "adapter",
        "available": _JERMOLENE_TIDDLYWIKI5_AVAILABLE,
        "load_error": _JERMOLENE_TIDDLYWIKI5_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jermolene_tiddlywiki5_available",
            "jermolene_tiddlywiki5_memory_add",
            "jermolene_tiddlywiki5_memory_search",
        ],
    }


__all__ = [
    "is_jermolene_tiddlywiki5_available",
    "jermolene_tiddlywiki5_memory_add",
    "jermolene_tiddlywiki5_memory_search",
    "jermolene_tiddlywiki5_get_info",
]

if _JERMOLENE_TIDDLYWIKI5_AVAILABLE:
    _logger.info("Jermolene/TiddlyWiki5 adapter configured")
else:
    _logger.debug("Jermolene/TiddlyWiki5 adapter not configured")
