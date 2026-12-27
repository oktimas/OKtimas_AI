"""tiktokshop-php integration for OKTIMAS.

tiktokshop-php (unverified) [1621] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dashingsoft/tiktok-shop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TIKTOK_SHOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIKTOK_SHOP_ENDPOINT = _val
        break
_TIKTOK_SHOP_AVAILABLE = bool(_TIKTOK_SHOP_ENDPOINT)
_TIKTOK_SHOP_IMPORT_ERROR = None if _TIKTOK_SHOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tiktokshop-php adapter"
)


_logger = logging.getLogger("oktimas.tiktok_shop")


def is_tiktok_shop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TIKTOK_SHOP_AVAILABLE


def tiktok_shop_memory_add(text: str, namespace: str = "tiktok_shop") -> str:
    """Store a note in the OKTIMAS memory layer under the tiktokshop-php namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tiktok_shop_memory_search(query: str, namespace: str = "tiktok_shop", k: int = 3) -> list:
    """Search OKTIMAS memory for tiktokshop-php notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tiktok_shop_get_info() -> dict:
    """Return tiktokshop-php integration info for discovery/registry."""
    return {
        "name": "tiktokshop-php",
        "repo": "https://github.com/dashingsoft/tiktok-shop",
        "license": "unverified",
        "kind": "adapter",
        "available": _TIKTOK_SHOP_AVAILABLE,
        "load_error": _TIKTOK_SHOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tiktok_shop_available",
            "tiktok_shop_memory_add",
            "tiktok_shop_memory_search",
        ],
    }


__all__ = [
    "is_tiktok_shop_available",
    "tiktok_shop_memory_add",
    "tiktok_shop_memory_search",
    "tiktok_shop_get_info",
]

if _TIKTOK_SHOP_AVAILABLE:
    _logger.info("tiktokshop-php adapter configured")
else:
    _logger.debug("tiktokshop-php adapter not configured")
