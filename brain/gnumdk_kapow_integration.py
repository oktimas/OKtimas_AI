"""gnumdk/kapow integration for OKTIMAS.

gnumdk/kapow (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gnumdk/kapow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GNUMDK_KAPOW_URL',)
_GNUMDK_KAPOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GNUMDK_KAPOW_ENDPOINT = _val
        break
_GNUMDK_KAPOW_AVAILABLE = bool(_GNUMDK_KAPOW_ENDPOINT)
_GNUMDK_KAPOW_IMPORT_ERROR = None if _GNUMDK_KAPOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gnumdk/kapow adapter"
)


_logger = logging.getLogger("oktimas.gnumdk_kapow")


def is_gnumdk_kapow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GNUMDK_KAPOW_AVAILABLE


def gnumdk_kapow_memory_add(text: str, namespace: str = "gnumdk_kapow") -> str:
    """Store a note in the OKTIMAS memory layer under the gnumdk/kapow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gnumdk_kapow_memory_search(query: str, namespace: str = "gnumdk_kapow", k: int = 3) -> list:
    """Search OKTIMAS memory for gnumdk/kapow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gnumdk_kapow_get_info() -> dict:
    """Return gnumdk/kapow integration info for discovery/registry."""
    return {
        "name": "gnumdk/kapow",
        "repo": "https://github.com/gnumdk/kapow",
        "license": "unverified",
        "kind": "adapter",
        "available": _GNUMDK_KAPOW_AVAILABLE,
        "load_error": _GNUMDK_KAPOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gnumdk_kapow_available",
            "gnumdk_kapow_memory_add",
            "gnumdk_kapow_memory_search",
        ],
    }


__all__ = [
    "is_gnumdk_kapow_available",
    "gnumdk_kapow_memory_add",
    "gnumdk_kapow_memory_search",
    "gnumdk_kapow_get_info",
]

if _GNUMDK_KAPOW_AVAILABLE:
    _logger.info("gnumdk/kapow adapter configured")
else:
    _logger.debug("gnumdk/kapow adapter not configured")
