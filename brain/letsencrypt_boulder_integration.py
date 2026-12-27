"""letsencrypt/boulder integration for OKTIMAS.

letsencrypt/boulder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/letsencrypt/boulder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LETSENCRYPT_BOULDER_URL',)
_LETSENCRYPT_BOULDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LETSENCRYPT_BOULDER_ENDPOINT = _val
        break
_LETSENCRYPT_BOULDER_AVAILABLE = bool(_LETSENCRYPT_BOULDER_ENDPOINT)
_LETSENCRYPT_BOULDER_IMPORT_ERROR = None if _LETSENCRYPT_BOULDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the letsencrypt/boulder adapter"
)


_logger = logging.getLogger("oktimas.letsencrypt_boulder")


def is_letsencrypt_boulder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LETSENCRYPT_BOULDER_AVAILABLE


def letsencrypt_boulder_memory_add(text: str, namespace: str = "letsencrypt_boulder") -> str:
    """Store a note in the OKTIMAS memory layer under the letsencrypt/boulder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def letsencrypt_boulder_memory_search(query: str, namespace: str = "letsencrypt_boulder", k: int = 3) -> list:
    """Search OKTIMAS memory for letsencrypt/boulder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def letsencrypt_boulder_get_info() -> dict:
    """Return letsencrypt/boulder integration info for discovery/registry."""
    return {
        "name": "letsencrypt/boulder",
        "repo": "https://github.com/letsencrypt/boulder",
        "license": "unverified",
        "kind": "adapter",
        "available": _LETSENCRYPT_BOULDER_AVAILABLE,
        "load_error": _LETSENCRYPT_BOULDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_letsencrypt_boulder_available",
            "letsencrypt_boulder_memory_add",
            "letsencrypt_boulder_memory_search",
        ],
    }


__all__ = [
    "is_letsencrypt_boulder_available",
    "letsencrypt_boulder_memory_add",
    "letsencrypt_boulder_memory_search",
    "letsencrypt_boulder_get_info",
]

if _LETSENCRYPT_BOULDER_AVAILABLE:
    _logger.info("letsencrypt/boulder adapter configured")
else:
    _logger.debug("letsencrypt/boulder adapter not configured")
