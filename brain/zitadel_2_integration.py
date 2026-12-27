"""zitadel integration for OKTIMAS.

zitadel (unverified) [1460] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zitadel/zitadel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZITADEL_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZITADEL_2_ENDPOINT = _val
        break
_ZITADEL_2_AVAILABLE = bool(_ZITADEL_2_ENDPOINT)
_ZITADEL_2_IMPORT_ERROR = None if _ZITADEL_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zitadel adapter"
)


_logger = logging.getLogger("oktimas.zitadel_2")


def is_zitadel_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZITADEL_2_AVAILABLE


def zitadel_2_memory_add(text: str, namespace: str = "zitadel_2") -> str:
    """Store a note in the OKTIMAS memory layer under the zitadel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zitadel_2_memory_search(query: str, namespace: str = "zitadel_2", k: int = 3) -> list:
    """Search OKTIMAS memory for zitadel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zitadel_2_get_info() -> dict:
    """Return zitadel integration info for discovery/registry."""
    return {
        "name": "zitadel",
        "repo": "https://github.com/zitadel/zitadel",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZITADEL_2_AVAILABLE,
        "load_error": _ZITADEL_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zitadel_2_available",
            "zitadel_2_memory_add",
            "zitadel_2_memory_search",
        ],
    }


__all__ = [
    "is_zitadel_2_available",
    "zitadel_2_memory_add",
    "zitadel_2_memory_search",
    "zitadel_2_get_info",
]

if _ZITADEL_2_AVAILABLE:
    _logger.info("zitadel adapter configured")
else:
    _logger.debug("zitadel adapter not configured")
