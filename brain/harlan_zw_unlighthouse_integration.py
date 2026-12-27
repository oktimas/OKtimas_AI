"""harlan-zw/unlighthouse integration for OKTIMAS.

harlan-zw/unlighthouse (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/harlan-zw/unlighthouse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HARLAN_ZW_UNLIGHTHOUSE_URL',)
_HARLAN_ZW_UNLIGHTHOUSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HARLAN_ZW_UNLIGHTHOUSE_ENDPOINT = _val
        break
_HARLAN_ZW_UNLIGHTHOUSE_AVAILABLE = bool(_HARLAN_ZW_UNLIGHTHOUSE_ENDPOINT)
_HARLAN_ZW_UNLIGHTHOUSE_IMPORT_ERROR = None if _HARLAN_ZW_UNLIGHTHOUSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the harlan-zw/unlighthouse adapter"
)


_logger = logging.getLogger("oktimas.harlan_zw_unlighthouse")


def is_harlan_zw_unlighthouse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HARLAN_ZW_UNLIGHTHOUSE_AVAILABLE


def harlan_zw_unlighthouse_memory_add(text: str, namespace: str = "harlan_zw_unlighthouse") -> str:
    """Store a note in the OKTIMAS memory layer under the harlan-zw/unlighthouse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def harlan_zw_unlighthouse_memory_search(query: str, namespace: str = "harlan_zw_unlighthouse", k: int = 3) -> list:
    """Search OKTIMAS memory for harlan-zw/unlighthouse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def harlan_zw_unlighthouse_get_info() -> dict:
    """Return harlan-zw/unlighthouse integration info for discovery/registry."""
    return {
        "name": "harlan-zw/unlighthouse",
        "repo": "https://github.com/harlan-zw/unlighthouse",
        "license": "unverified",
        "kind": "adapter",
        "available": _HARLAN_ZW_UNLIGHTHOUSE_AVAILABLE,
        "load_error": _HARLAN_ZW_UNLIGHTHOUSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_harlan_zw_unlighthouse_available",
            "harlan_zw_unlighthouse_memory_add",
            "harlan_zw_unlighthouse_memory_search",
        ],
    }


__all__ = [
    "is_harlan_zw_unlighthouse_available",
    "harlan_zw_unlighthouse_memory_add",
    "harlan_zw_unlighthouse_memory_search",
    "harlan_zw_unlighthouse_get_info",
]

if _HARLAN_ZW_UNLIGHTHOUSE_AVAILABLE:
    _logger.info("harlan-zw/unlighthouse adapter configured")
else:
    _logger.debug("harlan-zw/unlighthouse adapter not configured")
