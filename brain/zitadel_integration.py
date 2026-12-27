"""ZITADEL integration for OKTIMAS.

ZITADEL (unverified) [417] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zitadel/zitadel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZITADEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZITADEL_ENDPOINT = _val
        break
_ZITADEL_AVAILABLE = bool(_ZITADEL_ENDPOINT)
_ZITADEL_IMPORT_ERROR = None if _ZITADEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ZITADEL adapter"
)


_logger = logging.getLogger("oktimas.zitadel")


def is_zitadel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZITADEL_AVAILABLE


def zitadel_memory_add(text: str, namespace: str = "zitadel") -> str:
    """Store a note in the OKTIMAS memory layer under the ZITADEL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zitadel_memory_search(query: str, namespace: str = "zitadel", k: int = 3) -> list:
    """Search OKTIMAS memory for ZITADEL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zitadel_get_info() -> dict:
    """Return ZITADEL integration info for discovery/registry."""
    return {
        "name": "ZITADEL",
        "repo": "https://github.com/zitadel/zitadel",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZITADEL_AVAILABLE,
        "load_error": _ZITADEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zitadel_available",
            "zitadel_memory_add",
            "zitadel_memory_search",
        ],
    }


__all__ = [
    "is_zitadel_available",
    "zitadel_memory_add",
    "zitadel_memory_search",
    "zitadel_get_info",
]

if _ZITADEL_AVAILABLE:
    _logger.info("ZITADEL adapter configured")
else:
    _logger.debug("ZITADEL adapter not configured")
