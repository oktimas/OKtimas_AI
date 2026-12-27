"""Requarks/wiki integration for OKTIMAS.

Requarks/wiki (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/requarks/wiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REQUARKS_WIKI_URL',)
_REQUARKS_WIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REQUARKS_WIKI_ENDPOINT = _val
        break
_REQUARKS_WIKI_AVAILABLE = bool(_REQUARKS_WIKI_ENDPOINT)
_REQUARKS_WIKI_IMPORT_ERROR = None if _REQUARKS_WIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Requarks/wiki adapter"
)


_logger = logging.getLogger("oktimas.requarks_wiki")


def is_requarks_wiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REQUARKS_WIKI_AVAILABLE


def requarks_wiki_memory_add(text: str, namespace: str = "requarks_wiki") -> str:
    """Store a note in the OKTIMAS memory layer under the Requarks/wiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def requarks_wiki_memory_search(query: str, namespace: str = "requarks_wiki", k: int = 3) -> list:
    """Search OKTIMAS memory for Requarks/wiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def requarks_wiki_get_info() -> dict:
    """Return Requarks/wiki integration info for discovery/registry."""
    return {
        "name": "Requarks/wiki",
        "repo": "https://github.com/requarks/wiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _REQUARKS_WIKI_AVAILABLE,
        "load_error": _REQUARKS_WIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_requarks_wiki_available",
            "requarks_wiki_memory_add",
            "requarks_wiki_memory_search",
        ],
    }


__all__ = [
    "is_requarks_wiki_available",
    "requarks_wiki_memory_add",
    "requarks_wiki_memory_search",
    "requarks_wiki_get_info",
]

if _REQUARKS_WIKI_AVAILABLE:
    _logger.info("Requarks/wiki adapter configured")
else:
    _logger.debug("Requarks/wiki adapter not configured")
