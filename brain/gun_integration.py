"""gun integration for OKTIMAS.

gun (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/amark/gun

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GUN_URL',)
_GUN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GUN_ENDPOINT = _val
        break
_GUN_AVAILABLE = bool(_GUN_ENDPOINT)
_GUN_IMPORT_ERROR = None if _GUN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gun adapter"
)


_logger = logging.getLogger("oktimas.gun")


def is_gun_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GUN_AVAILABLE


def gun_memory_add(text: str, namespace: str = "gun") -> str:
    """Store a note in the OKTIMAS memory layer under the gun namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gun_memory_search(query: str, namespace: str = "gun", k: int = 3) -> list:
    """Search OKTIMAS memory for gun notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gun_get_info() -> dict:
    """Return gun integration info for discovery/registry."""
    return {
        "name": "gun",
        "repo": "https://github.com/amark/gun",
        "license": "unverified",
        "kind": "adapter",
        "available": _GUN_AVAILABLE,
        "load_error": _GUN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gun_available",
            "gun_memory_add",
            "gun_memory_search",
        ],
    }


__all__ = [
    "is_gun_available",
    "gun_memory_add",
    "gun_memory_search",
    "gun_get_info",
]

if _GUN_AVAILABLE:
    _logger.info("gun adapter configured")
else:
    _logger.debug("gun adapter not configured")
