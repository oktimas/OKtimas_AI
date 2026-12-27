"""zmap/zmap integration for OKTIMAS.

zmap/zmap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zmap/zmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZMAP_ZMAP_URL',)
_ZMAP_ZMAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZMAP_ZMAP_ENDPOINT = _val
        break
_ZMAP_ZMAP_AVAILABLE = bool(_ZMAP_ZMAP_ENDPOINT)
_ZMAP_ZMAP_IMPORT_ERROR = None if _ZMAP_ZMAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zmap/zmap adapter"
)


_logger = logging.getLogger("oktimas.zmap_zmap")


def is_zmap_zmap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZMAP_ZMAP_AVAILABLE


def zmap_zmap_memory_add(text: str, namespace: str = "zmap_zmap") -> str:
    """Store a note in the OKTIMAS memory layer under the zmap/zmap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zmap_zmap_memory_search(query: str, namespace: str = "zmap_zmap", k: int = 3) -> list:
    """Search OKTIMAS memory for zmap/zmap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zmap_zmap_get_info() -> dict:
    """Return zmap/zmap integration info for discovery/registry."""
    return {
        "name": "zmap/zmap",
        "repo": "https://github.com/zmap/zmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZMAP_ZMAP_AVAILABLE,
        "load_error": _ZMAP_ZMAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zmap_zmap_available",
            "zmap_zmap_memory_add",
            "zmap_zmap_memory_search",
        ],
    }


__all__ = [
    "is_zmap_zmap_available",
    "zmap_zmap_memory_add",
    "zmap_zmap_memory_search",
    "zmap_zmap_get_info",
]

if _ZMAP_ZMAP_AVAILABLE:
    _logger.info("zmap/zmap adapter configured")
else:
    _logger.debug("zmap/zmap adapter not configured")
