"""zxing/zxing integration for OKTIMAS.

zxing/zxing (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zxing/zxing

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZXING_ZXING_URL',)
_ZXING_ZXING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZXING_ZXING_ENDPOINT = _val
        break
_ZXING_ZXING_AVAILABLE = bool(_ZXING_ZXING_ENDPOINT)
_ZXING_ZXING_IMPORT_ERROR = None if _ZXING_ZXING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zxing/zxing adapter"
)


_logger = logging.getLogger("oktimas.zxing_zxing")


def is_zxing_zxing_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZXING_ZXING_AVAILABLE


def zxing_zxing_memory_add(text: str, namespace: str = "zxing_zxing") -> str:
    """Store a note in the OKTIMAS memory layer under the zxing/zxing namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zxing_zxing_memory_search(query: str, namespace: str = "zxing_zxing", k: int = 3) -> list:
    """Search OKTIMAS memory for zxing/zxing notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zxing_zxing_get_info() -> dict:
    """Return zxing/zxing integration info for discovery/registry."""
    return {
        "name": "zxing/zxing",
        "repo": "https://github.com/zxing/zxing",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZXING_ZXING_AVAILABLE,
        "load_error": _ZXING_ZXING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zxing_zxing_available",
            "zxing_zxing_memory_add",
            "zxing_zxing_memory_search",
        ],
    }


__all__ = [
    "is_zxing_zxing_available",
    "zxing_zxing_memory_add",
    "zxing_zxing_memory_search",
    "zxing_zxing_get_info",
]

if _ZXING_ZXING_AVAILABLE:
    _logger.info("zxing/zxing adapter configured")
else:
    _logger.debug("zxing/zxing adapter not configured")
