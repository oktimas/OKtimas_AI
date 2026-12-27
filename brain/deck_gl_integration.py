"""deck.gl integration for OKTIMAS.

deck.gl (unverified) [789] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/visgl/deck.gl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DECK_GL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DECK_GL_ENDPOINT = _val
        break
_DECK_GL_AVAILABLE = bool(_DECK_GL_ENDPOINT)
_DECK_GL_IMPORT_ERROR = None if _DECK_GL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deck.gl adapter"
)


_logger = logging.getLogger("oktimas.deck_gl")


def is_deck_gl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DECK_GL_AVAILABLE


def deck_gl_memory_add(text: str, namespace: str = "deck_gl") -> str:
    """Store a note in the OKTIMAS memory layer under the deck.gl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deck_gl_memory_search(query: str, namespace: str = "deck_gl", k: int = 3) -> list:
    """Search OKTIMAS memory for deck.gl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deck_gl_get_info() -> dict:
    """Return deck.gl integration info for discovery/registry."""
    return {
        "name": "deck.gl",
        "repo": "https://github.com/visgl/deck.gl",
        "license": "unverified",
        "kind": "adapter",
        "available": _DECK_GL_AVAILABLE,
        "load_error": _DECK_GL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deck_gl_available",
            "deck_gl_memory_add",
            "deck_gl_memory_search",
        ],
    }


__all__ = [
    "is_deck_gl_available",
    "deck_gl_memory_add",
    "deck_gl_memory_search",
    "deck_gl_get_info",
]

if _DECK_GL_AVAILABLE:
    _logger.info("deck.gl adapter configured")
else:
    _logger.debug("deck.gl adapter not configured")
