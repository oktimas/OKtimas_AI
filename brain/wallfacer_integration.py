"""wallfacer integration for OKTIMAS.

wallfacer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/changkun/wallfacer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WALLFACER_URL',)
_WALLFACER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WALLFACER_ENDPOINT = _val
        break
_WALLFACER_AVAILABLE = bool(_WALLFACER_ENDPOINT)
_WALLFACER_IMPORT_ERROR = None if _WALLFACER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wallfacer adapter"
)


_logger = logging.getLogger("oktimas.wallfacer")


def is_wallfacer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WALLFACER_AVAILABLE


def wallfacer_memory_add(text: str, namespace: str = "wallfacer") -> str:
    """Store a note in the OKTIMAS memory layer under the wallfacer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wallfacer_memory_search(query: str, namespace: str = "wallfacer", k: int = 3) -> list:
    """Search OKTIMAS memory for wallfacer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wallfacer_get_info() -> dict:
    """Return wallfacer integration info for discovery/registry."""
    return {
        "name": "wallfacer",
        "repo": "https://github.com/changkun/wallfacer",
        "license": "unverified",
        "kind": "adapter",
        "available": _WALLFACER_AVAILABLE,
        "load_error": _WALLFACER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wallfacer_available",
            "wallfacer_memory_add",
            "wallfacer_memory_search",
        ],
    }


__all__ = [
    "is_wallfacer_available",
    "wallfacer_memory_add",
    "wallfacer_memory_search",
    "wallfacer_get_info",
]

if _WALLFACER_AVAILABLE:
    _logger.info("wallfacer adapter configured")
else:
    _logger.debug("wallfacer adapter not configured")
