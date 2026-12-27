"""skales integration for OKTIMAS.

skales (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/skalesapp/skales

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKALES_URL',)
_SKALES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKALES_ENDPOINT = _val
        break
_SKALES_AVAILABLE = bool(_SKALES_ENDPOINT)
_SKALES_IMPORT_ERROR = None if _SKALES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the skales adapter"
)


_logger = logging.getLogger("oktimas.skales")


def is_skales_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKALES_AVAILABLE


def skales_memory_add(text: str, namespace: str = "skales") -> str:
    """Store a note in the OKTIMAS memory layer under the skales namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skales_memory_search(query: str, namespace: str = "skales", k: int = 3) -> list:
    """Search OKTIMAS memory for skales notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skales_get_info() -> dict:
    """Return skales integration info for discovery/registry."""
    return {
        "name": "skales",
        "repo": "https://github.com/skalesapp/skales",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKALES_AVAILABLE,
        "load_error": _SKALES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skales_available",
            "skales_memory_add",
            "skales_memory_search",
        ],
    }


__all__ = [
    "is_skales_available",
    "skales_memory_add",
    "skales_memory_search",
    "skales_get_info",
]

if _SKALES_AVAILABLE:
    _logger.info("skales adapter configured")
else:
    _logger.debug("skales adapter not configured")
