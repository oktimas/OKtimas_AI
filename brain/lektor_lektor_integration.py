"""lektor/lektor integration for OKTIMAS.

lektor/lektor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lektor/lektor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEKTOR_LEKTOR_URL',)
_LEKTOR_LEKTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEKTOR_LEKTOR_ENDPOINT = _val
        break
_LEKTOR_LEKTOR_AVAILABLE = bool(_LEKTOR_LEKTOR_ENDPOINT)
_LEKTOR_LEKTOR_IMPORT_ERROR = None if _LEKTOR_LEKTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lektor/lektor adapter"
)


_logger = logging.getLogger("oktimas.lektor_lektor")


def is_lektor_lektor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEKTOR_LEKTOR_AVAILABLE


def lektor_lektor_memory_add(text: str, namespace: str = "lektor_lektor") -> str:
    """Store a note in the OKTIMAS memory layer under the lektor/lektor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lektor_lektor_memory_search(query: str, namespace: str = "lektor_lektor", k: int = 3) -> list:
    """Search OKTIMAS memory for lektor/lektor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lektor_lektor_get_info() -> dict:
    """Return lektor/lektor integration info for discovery/registry."""
    return {
        "name": "lektor/lektor",
        "repo": "https://github.com/lektor/lektor",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEKTOR_LEKTOR_AVAILABLE,
        "load_error": _LEKTOR_LEKTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lektor_lektor_available",
            "lektor_lektor_memory_add",
            "lektor_lektor_memory_search",
        ],
    }


__all__ = [
    "is_lektor_lektor_available",
    "lektor_lektor_memory_add",
    "lektor_lektor_memory_search",
    "lektor_lektor_get_info",
]

if _LEKTOR_LEKTOR_AVAILABLE:
    _logger.info("lektor/lektor adapter configured")
else:
    _logger.debug("lektor/lektor adapter not configured")
