"""wikimedia/mediawiki integration for OKTIMAS.

wikimedia/mediawiki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wikimedia/mediawiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WIKIMEDIA_MEDIAWIKI_URL',)
_WIKIMEDIA_MEDIAWIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WIKIMEDIA_MEDIAWIKI_ENDPOINT = _val
        break
_WIKIMEDIA_MEDIAWIKI_AVAILABLE = bool(_WIKIMEDIA_MEDIAWIKI_ENDPOINT)
_WIKIMEDIA_MEDIAWIKI_IMPORT_ERROR = None if _WIKIMEDIA_MEDIAWIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wikimedia/mediawiki adapter"
)


_logger = logging.getLogger("oktimas.wikimedia_mediawiki")


def is_wikimedia_mediawiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WIKIMEDIA_MEDIAWIKI_AVAILABLE


def wikimedia_mediawiki_memory_add(text: str, namespace: str = "wikimedia_mediawiki") -> str:
    """Store a note in the OKTIMAS memory layer under the wikimedia/mediawiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wikimedia_mediawiki_memory_search(query: str, namespace: str = "wikimedia_mediawiki", k: int = 3) -> list:
    """Search OKTIMAS memory for wikimedia/mediawiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wikimedia_mediawiki_get_info() -> dict:
    """Return wikimedia/mediawiki integration info for discovery/registry."""
    return {
        "name": "wikimedia/mediawiki",
        "repo": "https://github.com/wikimedia/mediawiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _WIKIMEDIA_MEDIAWIKI_AVAILABLE,
        "load_error": _WIKIMEDIA_MEDIAWIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wikimedia_mediawiki_available",
            "wikimedia_mediawiki_memory_add",
            "wikimedia_mediawiki_memory_search",
        ],
    }


__all__ = [
    "is_wikimedia_mediawiki_available",
    "wikimedia_mediawiki_memory_add",
    "wikimedia_mediawiki_memory_search",
    "wikimedia_mediawiki_get_info",
]

if _WIKIMEDIA_MEDIAWIKI_AVAILABLE:
    _logger.info("wikimedia/mediawiki adapter configured")
else:
    _logger.debug("wikimedia/mediawiki adapter not configured")
