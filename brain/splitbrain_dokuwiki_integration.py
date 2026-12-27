"""splitbrain/dokuwiki integration for OKTIMAS.

splitbrain/dokuwiki (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/splitbrain/dokuwiki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPLITBRAIN_DOKUWIKI_URL',)
_SPLITBRAIN_DOKUWIKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPLITBRAIN_DOKUWIKI_ENDPOINT = _val
        break
_SPLITBRAIN_DOKUWIKI_AVAILABLE = bool(_SPLITBRAIN_DOKUWIKI_ENDPOINT)
_SPLITBRAIN_DOKUWIKI_IMPORT_ERROR = None if _SPLITBRAIN_DOKUWIKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the splitbrain/dokuwiki adapter"
)


_logger = logging.getLogger("oktimas.splitbrain_dokuwiki")


def is_splitbrain_dokuwiki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPLITBRAIN_DOKUWIKI_AVAILABLE


def splitbrain_dokuwiki_memory_add(text: str, namespace: str = "splitbrain_dokuwiki") -> str:
    """Store a note in the OKTIMAS memory layer under the splitbrain/dokuwiki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def splitbrain_dokuwiki_memory_search(query: str, namespace: str = "splitbrain_dokuwiki", k: int = 3) -> list:
    """Search OKTIMAS memory for splitbrain/dokuwiki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def splitbrain_dokuwiki_get_info() -> dict:
    """Return splitbrain/dokuwiki integration info for discovery/registry."""
    return {
        "name": "splitbrain/dokuwiki",
        "repo": "https://github.com/splitbrain/dokuwiki",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPLITBRAIN_DOKUWIKI_AVAILABLE,
        "load_error": _SPLITBRAIN_DOKUWIKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_splitbrain_dokuwiki_available",
            "splitbrain_dokuwiki_memory_add",
            "splitbrain_dokuwiki_memory_search",
        ],
    }


__all__ = [
    "is_splitbrain_dokuwiki_available",
    "splitbrain_dokuwiki_memory_add",
    "splitbrain_dokuwiki_memory_search",
    "splitbrain_dokuwiki_get_info",
]

if _SPLITBRAIN_DOKUWIKI_AVAILABLE:
    _logger.info("splitbrain/dokuwiki adapter configured")
else:
    _logger.debug("splitbrain/dokuwiki adapter not configured")
