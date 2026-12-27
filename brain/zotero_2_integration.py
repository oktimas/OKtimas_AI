"""zotero integration for OKTIMAS.

zotero (unverified) [1423] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zotero/zotero

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZOTERO_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOTERO_2_ENDPOINT = _val
        break
_ZOTERO_2_AVAILABLE = bool(_ZOTERO_2_ENDPOINT)
_ZOTERO_2_IMPORT_ERROR = None if _ZOTERO_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zotero adapter"
)


_logger = logging.getLogger("oktimas.zotero_2")


def is_zotero_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOTERO_2_AVAILABLE


def zotero_2_memory_add(text: str, namespace: str = "zotero_2") -> str:
    """Store a note in the OKTIMAS memory layer under the zotero namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zotero_2_memory_search(query: str, namespace: str = "zotero_2", k: int = 3) -> list:
    """Search OKTIMAS memory for zotero notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zotero_2_get_info() -> dict:
    """Return zotero integration info for discovery/registry."""
    return {
        "name": "zotero",
        "repo": "https://github.com/zotero/zotero",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOTERO_2_AVAILABLE,
        "load_error": _ZOTERO_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zotero_2_available",
            "zotero_2_memory_add",
            "zotero_2_memory_search",
        ],
    }


__all__ = [
    "is_zotero_2_available",
    "zotero_2_memory_add",
    "zotero_2_memory_search",
    "zotero_2_get_info",
]

if _ZOTERO_2_AVAILABLE:
    _logger.info("zotero adapter configured")
else:
    _logger.debug("zotero adapter not configured")
