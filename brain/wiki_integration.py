"""Wiki.js integration for OKTIMAS.

Wiki.js (unverified) [749] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/requarks/wiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WIKI_ENDPOINT = _val
        break
_WIKI_AVAILABLE = bool(_WIKI_ENDPOINT)
_WIKI_IMPORT_ERROR = None if _WIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Wiki.js adapter"
)


_logger = logging.getLogger("oktimas.wiki")


def is_wiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WIKI_AVAILABLE


def wiki_memory_add(text: str, namespace: str = "wiki") -> str:
    """Store a note in the OKTIMAS memory layer under the Wiki.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wiki_memory_search(query: str, namespace: str = "wiki", k: int = 3) -> list:
    """Search OKTIMAS memory for Wiki.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wiki_get_info() -> dict:
    """Return Wiki.js integration info for discovery/registry."""
    return {
        "name": "Wiki.js",
        "repo": "https://github.com/requarks/wiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _WIKI_AVAILABLE,
        "load_error": _WIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wiki_available",
            "wiki_memory_add",
            "wiki_memory_search",
        ],
    }


__all__ = [
    "is_wiki_available",
    "wiki_memory_add",
    "wiki_memory_search",
    "wiki_get_info",
]

if _WIKI_AVAILABLE:
    _logger.info("Wiki.js adapter configured")
else:
    _logger.debug("Wiki.js adapter not configured")
