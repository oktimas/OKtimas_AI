"""giuspen/cherrytree integration for OKTIMAS.

giuspen/cherrytree (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/giuspen/cherrytree

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GIUSPEN_CHERRYTREE_URL',)
_GIUSPEN_CHERRYTREE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GIUSPEN_CHERRYTREE_ENDPOINT = _val
        break
_GIUSPEN_CHERRYTREE_AVAILABLE = bool(_GIUSPEN_CHERRYTREE_ENDPOINT)
_GIUSPEN_CHERRYTREE_IMPORT_ERROR = None if _GIUSPEN_CHERRYTREE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the giuspen/cherrytree adapter"
)


_logger = logging.getLogger("oktimas.giuspen_cherrytree")


def is_giuspen_cherrytree_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GIUSPEN_CHERRYTREE_AVAILABLE


def giuspen_cherrytree_memory_add(text: str, namespace: str = "giuspen_cherrytree") -> str:
    """Store a note in the OKTIMAS memory layer under the giuspen/cherrytree namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def giuspen_cherrytree_memory_search(query: str, namespace: str = "giuspen_cherrytree", k: int = 3) -> list:
    """Search OKTIMAS memory for giuspen/cherrytree notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def giuspen_cherrytree_get_info() -> dict:
    """Return giuspen/cherrytree integration info for discovery/registry."""
    return {
        "name": "giuspen/cherrytree",
        "repo": "https://github.com/giuspen/cherrytree",
        "license": "unverified",
        "kind": "adapter",
        "available": _GIUSPEN_CHERRYTREE_AVAILABLE,
        "load_error": _GIUSPEN_CHERRYTREE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_giuspen_cherrytree_available",
            "giuspen_cherrytree_memory_add",
            "giuspen_cherrytree_memory_search",
        ],
    }


__all__ = [
    "is_giuspen_cherrytree_available",
    "giuspen_cherrytree_memory_add",
    "giuspen_cherrytree_memory_search",
    "giuspen_cherrytree_get_info",
]

if _GIUSPEN_CHERRYTREE_AVAILABLE:
    _logger.info("giuspen/cherrytree adapter configured")
else:
    _logger.debug("giuspen/cherrytree adapter not configured")
