"""lifetimes integration for OKTIMAS.

lifetimes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/camdavidsonpilon/lifetimes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIFETIMES_URL',)
_LIFETIMES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIFETIMES_ENDPOINT = _val
        break
_LIFETIMES_AVAILABLE = bool(_LIFETIMES_ENDPOINT)
_LIFETIMES_IMPORT_ERROR = None if _LIFETIMES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lifetimes adapter"
)


_logger = logging.getLogger("oktimas.lifetimes")


def is_lifetimes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIFETIMES_AVAILABLE


def lifetimes_memory_add(text: str, namespace: str = "lifetimes") -> str:
    """Store a note in the OKTIMAS memory layer under the lifetimes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lifetimes_memory_search(query: str, namespace: str = "lifetimes", k: int = 3) -> list:
    """Search OKTIMAS memory for lifetimes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lifetimes_get_info() -> dict:
    """Return lifetimes integration info for discovery/registry."""
    return {
        "name": "lifetimes",
        "repo": "https://github.com/camdavidsonpilon/lifetimes",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIFETIMES_AVAILABLE,
        "load_error": _LIFETIMES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lifetimes_available",
            "lifetimes_memory_add",
            "lifetimes_memory_search",
        ],
    }


__all__ = [
    "is_lifetimes_available",
    "lifetimes_memory_add",
    "lifetimes_memory_search",
    "lifetimes_get_info",
]

if _LIFETIMES_AVAILABLE:
    _logger.info("lifetimes adapter configured")
else:
    _logger.debug("lifetimes adapter not configured")
