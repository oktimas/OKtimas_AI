"""ether/etherpad-lite integration for OKTIMAS.

ether/etherpad-lite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ether/etherpad-lite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ETHER_ETHERPAD_LITE_URL',)
_ETHER_ETHERPAD_LITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETHER_ETHERPAD_LITE_ENDPOINT = _val
        break
_ETHER_ETHERPAD_LITE_AVAILABLE = bool(_ETHER_ETHERPAD_LITE_ENDPOINT)
_ETHER_ETHERPAD_LITE_IMPORT_ERROR = None if _ETHER_ETHERPAD_LITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ether/etherpad-lite adapter"
)


_logger = logging.getLogger("oktimas.ether_etherpad_lite")


def is_ether_etherpad_lite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETHER_ETHERPAD_LITE_AVAILABLE


def ether_etherpad_lite_memory_add(text: str, namespace: str = "ether_etherpad_lite") -> str:
    """Store a note in the OKTIMAS memory layer under the ether/etherpad-lite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ether_etherpad_lite_memory_search(query: str, namespace: str = "ether_etherpad_lite", k: int = 3) -> list:
    """Search OKTIMAS memory for ether/etherpad-lite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ether_etherpad_lite_get_info() -> dict:
    """Return ether/etherpad-lite integration info for discovery/registry."""
    return {
        "name": "ether/etherpad-lite",
        "repo": "https://github.com/ether/etherpad-lite",
        "license": "unverified",
        "kind": "adapter",
        "available": _ETHER_ETHERPAD_LITE_AVAILABLE,
        "load_error": _ETHER_ETHERPAD_LITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ether_etherpad_lite_available",
            "ether_etherpad_lite_memory_add",
            "ether_etherpad_lite_memory_search",
        ],
    }


__all__ = [
    "is_ether_etherpad_lite_available",
    "ether_etherpad_lite_memory_add",
    "ether_etherpad_lite_memory_search",
    "ether_etherpad_lite_get_info",
]

if _ETHER_ETHERPAD_LITE_AVAILABLE:
    _logger.info("ether/etherpad-lite adapter configured")
else:
    _logger.debug("ether/etherpad-lite adapter not configured")
