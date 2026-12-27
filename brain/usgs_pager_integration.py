"""usgs/pager integration for OKTIMAS.

usgs/pager (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/usgs/pager

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('USGS_PAGER_URL',)
_USGS_PAGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _USGS_PAGER_ENDPOINT = _val
        break
_USGS_PAGER_AVAILABLE = bool(_USGS_PAGER_ENDPOINT)
_USGS_PAGER_IMPORT_ERROR = None if _USGS_PAGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the usgs/pager adapter"
)


_logger = logging.getLogger("oktimas.usgs_pager")


def is_usgs_pager_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _USGS_PAGER_AVAILABLE


def usgs_pager_memory_add(text: str, namespace: str = "usgs_pager") -> str:
    """Store a note in the OKTIMAS memory layer under the usgs/pager namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def usgs_pager_memory_search(query: str, namespace: str = "usgs_pager", k: int = 3) -> list:
    """Search OKTIMAS memory for usgs/pager notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def usgs_pager_get_info() -> dict:
    """Return usgs/pager integration info for discovery/registry."""
    return {
        "name": "usgs/pager",
        "repo": "https://github.com/usgs/pager",
        "license": "unverified",
        "kind": "adapter",
        "available": _USGS_PAGER_AVAILABLE,
        "load_error": _USGS_PAGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_usgs_pager_available",
            "usgs_pager_memory_add",
            "usgs_pager_memory_search",
        ],
    }


__all__ = [
    "is_usgs_pager_available",
    "usgs_pager_memory_add",
    "usgs_pager_memory_search",
    "usgs_pager_get_info",
]

if _USGS_PAGER_AVAILABLE:
    _logger.info("usgs/pager adapter configured")
else:
    _logger.debug("usgs/pager adapter not configured")
