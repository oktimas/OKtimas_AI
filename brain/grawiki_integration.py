"""GraWiki integration for OKTIMAS.

GraWiki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/maddataanalyst/grawiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAWIKI_URL',)
_GRAWIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAWIKI_ENDPOINT = _val
        break
_GRAWIKI_AVAILABLE = bool(_GRAWIKI_ENDPOINT)
_GRAWIKI_IMPORT_ERROR = None if _GRAWIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GraWiki adapter"
)


_logger = logging.getLogger("oktimas.grawiki")


def is_grawiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAWIKI_AVAILABLE


def grawiki_memory_add(text: str, namespace: str = "grawiki") -> str:
    """Store a note in the OKTIMAS memory layer under the GraWiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grawiki_memory_search(query: str, namespace: str = "grawiki", k: int = 3) -> list:
    """Search OKTIMAS memory for GraWiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grawiki_get_info() -> dict:
    """Return GraWiki integration info for discovery/registry."""
    return {
        "name": "GraWiki",
        "repo": "https://github.com/maddataanalyst/grawiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRAWIKI_AVAILABLE,
        "load_error": _GRAWIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grawiki_available",
            "grawiki_memory_add",
            "grawiki_memory_search",
        ],
    }


__all__ = [
    "is_grawiki_available",
    "grawiki_memory_add",
    "grawiki_memory_search",
    "grawiki_get_info",
]

if _GRAWIKI_AVAILABLE:
    _logger.info("GraWiki adapter configured")
else:
    _logger.debug("GraWiki adapter not configured")
