"""happy integration for OKTIMAS.

happy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/slopus/happy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HAPPY_URL',)
_HAPPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HAPPY_ENDPOINT = _val
        break
_HAPPY_AVAILABLE = bool(_HAPPY_ENDPOINT)
_HAPPY_IMPORT_ERROR = None if _HAPPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the happy adapter"
)


_logger = logging.getLogger("oktimas.happy")


def is_happy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HAPPY_AVAILABLE


def happy_memory_add(text: str, namespace: str = "happy") -> str:
    """Store a note in the OKTIMAS memory layer under the happy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def happy_memory_search(query: str, namespace: str = "happy", k: int = 3) -> list:
    """Search OKTIMAS memory for happy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def happy_get_info() -> dict:
    """Return happy integration info for discovery/registry."""
    return {
        "name": "happy",
        "repo": "https://github.com/slopus/happy",
        "license": "unverified",
        "kind": "adapter",
        "available": _HAPPY_AVAILABLE,
        "load_error": _HAPPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_happy_available",
            "happy_memory_add",
            "happy_memory_search",
        ],
    }


__all__ = [
    "is_happy_available",
    "happy_memory_add",
    "happy_memory_search",
    "happy_get_info",
]

if _HAPPY_AVAILABLE:
    _logger.info("happy adapter configured")
else:
    _logger.debug("happy adapter not configured")
