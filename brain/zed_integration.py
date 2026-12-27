"""Zed integration for OKTIMAS.

Zed (unverified) [453] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zed-industries/zed

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZED_ENDPOINT = _val
        break
_ZED_AVAILABLE = bool(_ZED_ENDPOINT)
_ZED_IMPORT_ERROR = None if _ZED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zed adapter"
)


_logger = logging.getLogger("oktimas.zed")


def is_zed_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZED_AVAILABLE


def zed_memory_add(text: str, namespace: str = "zed") -> str:
    """Store a note in the OKTIMAS memory layer under the Zed namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zed_memory_search(query: str, namespace: str = "zed", k: int = 3) -> list:
    """Search OKTIMAS memory for Zed notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zed_get_info() -> dict:
    """Return Zed integration info for discovery/registry."""
    return {
        "name": "Zed",
        "repo": "https://github.com/zed-industries/zed",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZED_AVAILABLE,
        "load_error": _ZED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zed_available",
            "zed_memory_add",
            "zed_memory_search",
        ],
    }


__all__ = [
    "is_zed_available",
    "zed_memory_add",
    "zed_memory_search",
    "zed_get_info",
]

if _ZED_AVAILABLE:
    _logger.info("Zed adapter configured")
else:
    _logger.debug("Zed adapter not configured")
