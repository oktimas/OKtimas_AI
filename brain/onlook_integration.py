"""onlook integration for OKTIMAS.

onlook (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/onlook-dev/onlook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ONLOOK_URL',)
_ONLOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ONLOOK_ENDPOINT = _val
        break
_ONLOOK_AVAILABLE = bool(_ONLOOK_ENDPOINT)
_ONLOOK_IMPORT_ERROR = None if _ONLOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the onlook adapter"
)


_logger = logging.getLogger("oktimas.onlook")


def is_onlook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ONLOOK_AVAILABLE


def onlook_memory_add(text: str, namespace: str = "onlook") -> str:
    """Store a note in the OKTIMAS memory layer under the onlook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def onlook_memory_search(query: str, namespace: str = "onlook", k: int = 3) -> list:
    """Search OKTIMAS memory for onlook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def onlook_get_info() -> dict:
    """Return onlook integration info for discovery/registry."""
    return {
        "name": "onlook",
        "repo": "https://github.com/onlook-dev/onlook",
        "license": "unverified",
        "kind": "adapter",
        "available": _ONLOOK_AVAILABLE,
        "load_error": _ONLOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_onlook_available",
            "onlook_memory_add",
            "onlook_memory_search",
        ],
    }


__all__ = [
    "is_onlook_available",
    "onlook_memory_add",
    "onlook_memory_search",
    "onlook_get_info",
]

if _ONLOOK_AVAILABLE:
    _logger.info("onlook adapter configured")
else:
    _logger.debug("onlook adapter not configured")
