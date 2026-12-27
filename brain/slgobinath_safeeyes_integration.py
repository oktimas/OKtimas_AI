"""slgobinath/SafeEyes integration for OKTIMAS.

slgobinath/SafeEyes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/slgobinath/SafeEyes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SLGOBINATH_SAFEEYES_URL',)
_SLGOBINATH_SAFEEYES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SLGOBINATH_SAFEEYES_ENDPOINT = _val
        break
_SLGOBINATH_SAFEEYES_AVAILABLE = bool(_SLGOBINATH_SAFEEYES_ENDPOINT)
_SLGOBINATH_SAFEEYES_IMPORT_ERROR = None if _SLGOBINATH_SAFEEYES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the slgobinath/SafeEyes adapter"
)


_logger = logging.getLogger("oktimas.slgobinath_safeeyes")


def is_slgobinath_safeeyes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SLGOBINATH_SAFEEYES_AVAILABLE


def slgobinath_safeeyes_memory_add(text: str, namespace: str = "slgobinath_safeeyes") -> str:
    """Store a note in the OKTIMAS memory layer under the slgobinath/SafeEyes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def slgobinath_safeeyes_memory_search(query: str, namespace: str = "slgobinath_safeeyes", k: int = 3) -> list:
    """Search OKTIMAS memory for slgobinath/SafeEyes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def slgobinath_safeeyes_get_info() -> dict:
    """Return slgobinath/SafeEyes integration info for discovery/registry."""
    return {
        "name": "slgobinath/SafeEyes",
        "repo": "https://github.com/slgobinath/SafeEyes",
        "license": "unverified",
        "kind": "adapter",
        "available": _SLGOBINATH_SAFEEYES_AVAILABLE,
        "load_error": _SLGOBINATH_SAFEEYES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_slgobinath_safeeyes_available",
            "slgobinath_safeeyes_memory_add",
            "slgobinath_safeeyes_memory_search",
        ],
    }


__all__ = [
    "is_slgobinath_safeeyes_available",
    "slgobinath_safeeyes_memory_add",
    "slgobinath_safeeyes_memory_search",
    "slgobinath_safeeyes_get_info",
]

if _SLGOBINATH_SAFEEYES_AVAILABLE:
    _logger.info("slgobinath/SafeEyes adapter configured")
else:
    _logger.debug("slgobinath/SafeEyes adapter not configured")
