"""tarobird integration for OKTIMAS.

tarobird (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloveric/tarobird

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAROBIRD_URL',)
_TAROBIRD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAROBIRD_ENDPOINT = _val
        break
_TAROBIRD_AVAILABLE = bool(_TAROBIRD_ENDPOINT)
_TAROBIRD_IMPORT_ERROR = None if _TAROBIRD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tarobird adapter"
)


_logger = logging.getLogger("oktimas.tarobird")


def is_tarobird_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAROBIRD_AVAILABLE


def tarobird_memory_add(text: str, namespace: str = "tarobird") -> str:
    """Store a note in the OKTIMAS memory layer under the tarobird namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tarobird_memory_search(query: str, namespace: str = "tarobird", k: int = 3) -> list:
    """Search OKTIMAS memory for tarobird notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tarobird_get_info() -> dict:
    """Return tarobird integration info for discovery/registry."""
    return {
        "name": "tarobird",
        "repo": "https://github.com/cloveric/tarobird",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAROBIRD_AVAILABLE,
        "load_error": _TAROBIRD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tarobird_available",
            "tarobird_memory_add",
            "tarobird_memory_search",
        ],
    }


__all__ = [
    "is_tarobird_available",
    "tarobird_memory_add",
    "tarobird_memory_search",
    "tarobird_get_info",
]

if _TAROBIRD_AVAILABLE:
    _logger.info("tarobird adapter configured")
else:
    _logger.debug("tarobird adapter not configured")
