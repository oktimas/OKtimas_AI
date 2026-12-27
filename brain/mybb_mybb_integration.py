"""mybb/mybb integration for OKTIMAS.

mybb/mybb (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mybb/mybb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MYBB_MYBB_URL',)
_MYBB_MYBB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MYBB_MYBB_ENDPOINT = _val
        break
_MYBB_MYBB_AVAILABLE = bool(_MYBB_MYBB_ENDPOINT)
_MYBB_MYBB_IMPORT_ERROR = None if _MYBB_MYBB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mybb/mybb adapter"
)


_logger = logging.getLogger("oktimas.mybb_mybb")


def is_mybb_mybb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MYBB_MYBB_AVAILABLE


def mybb_mybb_memory_add(text: str, namespace: str = "mybb_mybb") -> str:
    """Store a note in the OKTIMAS memory layer under the mybb/mybb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mybb_mybb_memory_search(query: str, namespace: str = "mybb_mybb", k: int = 3) -> list:
    """Search OKTIMAS memory for mybb/mybb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mybb_mybb_get_info() -> dict:
    """Return mybb/mybb integration info for discovery/registry."""
    return {
        "name": "mybb/mybb",
        "repo": "https://github.com/mybb/mybb",
        "license": "unverified",
        "kind": "adapter",
        "available": _MYBB_MYBB_AVAILABLE,
        "load_error": _MYBB_MYBB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mybb_mybb_available",
            "mybb_mybb_memory_add",
            "mybb_mybb_memory_search",
        ],
    }


__all__ = [
    "is_mybb_mybb_available",
    "mybb_mybb_memory_add",
    "mybb_mybb_memory_search",
    "mybb_mybb_get_info",
]

if _MYBB_MYBB_AVAILABLE:
    _logger.info("mybb/mybb adapter configured")
else:
    _logger.debug("mybb/mybb adapter not configured")
