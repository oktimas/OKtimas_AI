"""mysociety/alaveteli integration for OKTIMAS.

mysociety/alaveteli (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mysociety/alaveteli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MYSOCIETY_ALAVETELI_URL',)
_MYSOCIETY_ALAVETELI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MYSOCIETY_ALAVETELI_ENDPOINT = _val
        break
_MYSOCIETY_ALAVETELI_AVAILABLE = bool(_MYSOCIETY_ALAVETELI_ENDPOINT)
_MYSOCIETY_ALAVETELI_IMPORT_ERROR = None if _MYSOCIETY_ALAVETELI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mysociety/alaveteli adapter"
)


_logger = logging.getLogger("oktimas.mysociety_alaveteli")


def is_mysociety_alaveteli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MYSOCIETY_ALAVETELI_AVAILABLE


def mysociety_alaveteli_memory_add(text: str, namespace: str = "mysociety_alaveteli") -> str:
    """Store a note in the OKTIMAS memory layer under the mysociety/alaveteli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mysociety_alaveteli_memory_search(query: str, namespace: str = "mysociety_alaveteli", k: int = 3) -> list:
    """Search OKTIMAS memory for mysociety/alaveteli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mysociety_alaveteli_get_info() -> dict:
    """Return mysociety/alaveteli integration info for discovery/registry."""
    return {
        "name": "mysociety/alaveteli",
        "repo": "https://github.com/mysociety/alaveteli",
        "license": "unverified",
        "kind": "adapter",
        "available": _MYSOCIETY_ALAVETELI_AVAILABLE,
        "load_error": _MYSOCIETY_ALAVETELI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mysociety_alaveteli_available",
            "mysociety_alaveteli_memory_add",
            "mysociety_alaveteli_memory_search",
        ],
    }


__all__ = [
    "is_mysociety_alaveteli_available",
    "mysociety_alaveteli_memory_add",
    "mysociety_alaveteli_memory_search",
    "mysociety_alaveteli_get_info",
]

if _MYSOCIETY_ALAVETELI_AVAILABLE:
    _logger.info("mysociety/alaveteli adapter configured")
else:
    _logger.debug("mysociety/alaveteli adapter not configured")
