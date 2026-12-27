"""rtk integration for OKTIMAS.

rtk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rtk-ai/rtk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RTK_URL',)
_RTK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RTK_ENDPOINT = _val
        break
_RTK_AVAILABLE = bool(_RTK_ENDPOINT)
_RTK_IMPORT_ERROR = None if _RTK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rtk adapter"
)


_logger = logging.getLogger("oktimas.rtk")


def is_rtk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RTK_AVAILABLE


def rtk_memory_add(text: str, namespace: str = "rtk") -> str:
    """Store a note in the OKTIMAS memory layer under the rtk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rtk_memory_search(query: str, namespace: str = "rtk", k: int = 3) -> list:
    """Search OKTIMAS memory for rtk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rtk_get_info() -> dict:
    """Return rtk integration info for discovery/registry."""
    return {
        "name": "rtk",
        "repo": "https://github.com/rtk-ai/rtk",
        "license": "unverified",
        "kind": "adapter",
        "available": _RTK_AVAILABLE,
        "load_error": _RTK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rtk_available",
            "rtk_memory_add",
            "rtk_memory_search",
        ],
    }


__all__ = [
    "is_rtk_available",
    "rtk_memory_add",
    "rtk_memory_search",
    "rtk_get_info",
]

if _RTK_AVAILABLE:
    _logger.info("rtk adapter configured")
else:
    _logger.debug("rtk adapter not configured")
