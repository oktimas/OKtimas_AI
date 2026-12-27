"""mediasoup integration for OKTIMAS.

mediasoup (unverified) [697] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/versatica/mediasoup

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MEDIASOUP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDIASOUP_ENDPOINT = _val
        break
_MEDIASOUP_AVAILABLE = bool(_MEDIASOUP_ENDPOINT)
_MEDIASOUP_IMPORT_ERROR = None if _MEDIASOUP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mediasoup adapter"
)


_logger = logging.getLogger("oktimas.mediasoup")


def is_mediasoup_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDIASOUP_AVAILABLE


def mediasoup_memory_add(text: str, namespace: str = "mediasoup") -> str:
    """Store a note in the OKTIMAS memory layer under the mediasoup namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mediasoup_memory_search(query: str, namespace: str = "mediasoup", k: int = 3) -> list:
    """Search OKTIMAS memory for mediasoup notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mediasoup_get_info() -> dict:
    """Return mediasoup integration info for discovery/registry."""
    return {
        "name": "mediasoup",
        "repo": "https://github.com/versatica/mediasoup",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEDIASOUP_AVAILABLE,
        "load_error": _MEDIASOUP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mediasoup_available",
            "mediasoup_memory_add",
            "mediasoup_memory_search",
        ],
    }


__all__ = [
    "is_mediasoup_available",
    "mediasoup_memory_add",
    "mediasoup_memory_search",
    "mediasoup_get_info",
]

if _MEDIASOUP_AVAILABLE:
    _logger.info("mediasoup adapter configured")
else:
    _logger.debug("mediasoup adapter not configured")
