"""TikiWiki/tikiwiki integration for OKTIMAS.

TikiWiki/tikiwiki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TikiWiki/tikiwiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TIKIWIKI_TIKIWIKI_URL',)
_TIKIWIKI_TIKIWIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIKIWIKI_TIKIWIKI_ENDPOINT = _val
        break
_TIKIWIKI_TIKIWIKI_AVAILABLE = bool(_TIKIWIKI_TIKIWIKI_ENDPOINT)
_TIKIWIKI_TIKIWIKI_IMPORT_ERROR = None if _TIKIWIKI_TIKIWIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TikiWiki/tikiwiki adapter"
)


_logger = logging.getLogger("oktimas.tikiwiki_tikiwiki")


def is_tikiwiki_tikiwiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIKIWIKI_TIKIWIKI_AVAILABLE


def tikiwiki_tikiwiki_memory_add(text: str, namespace: str = "tikiwiki_tikiwiki") -> str:
    """Store a note in the OKTIMAS memory layer under the TikiWiki/tikiwiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tikiwiki_tikiwiki_memory_search(query: str, namespace: str = "tikiwiki_tikiwiki", k: int = 3) -> list:
    """Search OKTIMAS memory for TikiWiki/tikiwiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tikiwiki_tikiwiki_get_info() -> dict:
    """Return TikiWiki/tikiwiki integration info for discovery/registry."""
    return {
        "name": "TikiWiki/tikiwiki",
        "repo": "https://github.com/TikiWiki/tikiwiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIKIWIKI_TIKIWIKI_AVAILABLE,
        "load_error": _TIKIWIKI_TIKIWIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tikiwiki_tikiwiki_available",
            "tikiwiki_tikiwiki_memory_add",
            "tikiwiki_tikiwiki_memory_search",
        ],
    }


__all__ = [
    "is_tikiwiki_tikiwiki_available",
    "tikiwiki_tikiwiki_memory_add",
    "tikiwiki_tikiwiki_memory_search",
    "tikiwiki_tikiwiki_get_info",
]

if _TIKIWIKI_TIKIWIKI_AVAILABLE:
    _logger.info("TikiWiki/tikiwiki adapter configured")
else:
    _logger.debug("TikiWiki/tikiwiki adapter not configured")
