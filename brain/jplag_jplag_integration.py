"""jplag/JPlag integration for OKTIMAS.

jplag/JPlag (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jplag/JPlag

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JPLAG_JPLAG_URL',)
_JPLAG_JPLAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JPLAG_JPLAG_ENDPOINT = _val
        break
_JPLAG_JPLAG_AVAILABLE = bool(_JPLAG_JPLAG_ENDPOINT)
_JPLAG_JPLAG_IMPORT_ERROR = None if _JPLAG_JPLAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jplag/JPlag adapter"
)


_logger = logging.getLogger("oktimas.jplag_jplag")


def is_jplag_jplag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JPLAG_JPLAG_AVAILABLE


def jplag_jplag_memory_add(text: str, namespace: str = "jplag_jplag") -> str:
    """Store a note in the OKTIMAS memory layer under the jplag/JPlag namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jplag_jplag_memory_search(query: str, namespace: str = "jplag_jplag", k: int = 3) -> list:
    """Search OKTIMAS memory for jplag/JPlag notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jplag_jplag_get_info() -> dict:
    """Return jplag/JPlag integration info for discovery/registry."""
    return {
        "name": "jplag/JPlag",
        "repo": "https://github.com/jplag/JPlag",
        "license": "unverified",
        "kind": "adapter",
        "available": _JPLAG_JPLAG_AVAILABLE,
        "load_error": _JPLAG_JPLAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jplag_jplag_available",
            "jplag_jplag_memory_add",
            "jplag_jplag_memory_search",
        ],
    }


__all__ = [
    "is_jplag_jplag_available",
    "jplag_jplag_memory_add",
    "jplag_jplag_memory_search",
    "jplag_jplag_get_info",
]

if _JPLAG_JPLAG_AVAILABLE:
    _logger.info("jplag/JPlag adapter configured")
else:
    _logger.debug("jplag/JPlag adapter not configured")
