"""OpenWrt integration for OKTIMAS.

OpenWrt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openwrt/openwrt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWRT_URL',)
_OPENWRT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWRT_ENDPOINT = _val
        break
_OPENWRT_AVAILABLE = bool(_OPENWRT_ENDPOINT)
_OPENWRT_IMPORT_ERROR = None if _OPENWRT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenWrt adapter"
)


_logger = logging.getLogger("oktimas.openwrt")


def is_openwrt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWRT_AVAILABLE


def openwrt_memory_add(text: str, namespace: str = "openwrt") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenWrt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwrt_memory_search(query: str, namespace: str = "openwrt", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenWrt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwrt_get_info() -> dict:
    """Return OpenWrt integration info for discovery/registry."""
    return {
        "name": "OpenWrt",
        "repo": "https://github.com/openwrt/openwrt",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWRT_AVAILABLE,
        "load_error": _OPENWRT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwrt_available",
            "openwrt_memory_add",
            "openwrt_memory_search",
        ],
    }


__all__ = [
    "is_openwrt_available",
    "openwrt_memory_add",
    "openwrt_memory_search",
    "openwrt_get_info",
]

if _OPENWRT_AVAILABLE:
    _logger.info("OpenWrt adapter configured")
else:
    _logger.debug("OpenWrt adapter not configured")
