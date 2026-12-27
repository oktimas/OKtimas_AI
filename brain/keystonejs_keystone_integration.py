"""keystonejs/keystone integration for OKTIMAS.

keystonejs/keystone (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/keystonejs/keystone

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KEYSTONEJS_KEYSTONE_URL',)
_KEYSTONEJS_KEYSTONE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KEYSTONEJS_KEYSTONE_ENDPOINT = _val
        break
_KEYSTONEJS_KEYSTONE_AVAILABLE = bool(_KEYSTONEJS_KEYSTONE_ENDPOINT)
_KEYSTONEJS_KEYSTONE_IMPORT_ERROR = None if _KEYSTONEJS_KEYSTONE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the keystonejs/keystone adapter"
)


_logger = logging.getLogger("oktimas.keystonejs_keystone")


def is_keystonejs_keystone_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KEYSTONEJS_KEYSTONE_AVAILABLE


def keystonejs_keystone_memory_add(text: str, namespace: str = "keystonejs_keystone") -> str:
    """Store a note in the OKTIMAS memory layer under the keystonejs/keystone namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def keystonejs_keystone_memory_search(query: str, namespace: str = "keystonejs_keystone", k: int = 3) -> list:
    """Search OKTIMAS memory for keystonejs/keystone notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def keystonejs_keystone_get_info() -> dict:
    """Return keystonejs/keystone integration info for discovery/registry."""
    return {
        "name": "keystonejs/keystone",
        "repo": "https://github.com/keystonejs/keystone",
        "license": "unverified",
        "kind": "adapter",
        "available": _KEYSTONEJS_KEYSTONE_AVAILABLE,
        "load_error": _KEYSTONEJS_KEYSTONE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_keystonejs_keystone_available",
            "keystonejs_keystone_memory_add",
            "keystonejs_keystone_memory_search",
        ],
    }


__all__ = [
    "is_keystonejs_keystone_available",
    "keystonejs_keystone_memory_add",
    "keystonejs_keystone_memory_search",
    "keystonejs_keystone_get_info",
]

if _KEYSTONEJS_KEYSTONE_AVAILABLE:
    _logger.info("keystonejs/keystone adapter configured")
else:
    _logger.debug("keystonejs/keystone adapter not configured")
