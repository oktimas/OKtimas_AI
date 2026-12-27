"""letsencrypt/pebble integration for OKTIMAS.

letsencrypt/pebble (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/letsencrypt/pebble

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LETSENCRYPT_PEBBLE_URL',)
_LETSENCRYPT_PEBBLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LETSENCRYPT_PEBBLE_ENDPOINT = _val
        break
_LETSENCRYPT_PEBBLE_AVAILABLE = bool(_LETSENCRYPT_PEBBLE_ENDPOINT)
_LETSENCRYPT_PEBBLE_IMPORT_ERROR = None if _LETSENCRYPT_PEBBLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the letsencrypt/pebble adapter"
)


_logger = logging.getLogger("oktimas.letsencrypt_pebble")


def is_letsencrypt_pebble_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LETSENCRYPT_PEBBLE_AVAILABLE


def letsencrypt_pebble_memory_add(text: str, namespace: str = "letsencrypt_pebble") -> str:
    """Store a note in the OKTIMAS memory layer under the letsencrypt/pebble namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def letsencrypt_pebble_memory_search(query: str, namespace: str = "letsencrypt_pebble", k: int = 3) -> list:
    """Search OKTIMAS memory for letsencrypt/pebble notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def letsencrypt_pebble_get_info() -> dict:
    """Return letsencrypt/pebble integration info for discovery/registry."""
    return {
        "name": "letsencrypt/pebble",
        "repo": "https://github.com/letsencrypt/pebble",
        "license": "unverified",
        "kind": "adapter",
        "available": _LETSENCRYPT_PEBBLE_AVAILABLE,
        "load_error": _LETSENCRYPT_PEBBLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_letsencrypt_pebble_available",
            "letsencrypt_pebble_memory_add",
            "letsencrypt_pebble_memory_search",
        ],
    }


__all__ = [
    "is_letsencrypt_pebble_available",
    "letsencrypt_pebble_memory_add",
    "letsencrypt_pebble_memory_search",
    "letsencrypt_pebble_get_info",
]

if _LETSENCRYPT_PEBBLE_AVAILABLE:
    _logger.info("letsencrypt/pebble adapter configured")
else:
    _logger.debug("letsencrypt/pebble adapter not configured")
