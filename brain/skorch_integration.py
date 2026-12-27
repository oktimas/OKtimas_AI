"""skorch integration for OKTIMAS.

skorch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/skorch-dev/skorch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKORCH_URL',)
_SKORCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKORCH_ENDPOINT = _val
        break
_SKORCH_AVAILABLE = bool(_SKORCH_ENDPOINT)
_SKORCH_IMPORT_ERROR = None if _SKORCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the skorch adapter"
)


_logger = logging.getLogger("oktimas.skorch")


def is_skorch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKORCH_AVAILABLE


def skorch_memory_add(text: str, namespace: str = "skorch") -> str:
    """Store a note in the OKTIMAS memory layer under the skorch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skorch_memory_search(query: str, namespace: str = "skorch", k: int = 3) -> list:
    """Search OKTIMAS memory for skorch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skorch_get_info() -> dict:
    """Return skorch integration info for discovery/registry."""
    return {
        "name": "skorch",
        "repo": "https://github.com/skorch-dev/skorch",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKORCH_AVAILABLE,
        "load_error": _SKORCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skorch_available",
            "skorch_memory_add",
            "skorch_memory_search",
        ],
    }


__all__ = [
    "is_skorch_available",
    "skorch_memory_add",
    "skorch_memory_search",
    "skorch_get_info",
]

if _SKORCH_AVAILABLE:
    _logger.info("skorch adapter configured")
else:
    _logger.debug("skorch adapter not configured")
