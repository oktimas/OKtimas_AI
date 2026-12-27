"""anarlog integration for OKTIMAS.

anarlog (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fastrepl/anarlog

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANARLOG_URL',)
_ANARLOG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANARLOG_ENDPOINT = _val
        break
_ANARLOG_AVAILABLE = bool(_ANARLOG_ENDPOINT)
_ANARLOG_IMPORT_ERROR = None if _ANARLOG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the anarlog adapter"
)


_logger = logging.getLogger("oktimas.anarlog")


def is_anarlog_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANARLOG_AVAILABLE


def anarlog_memory_add(text: str, namespace: str = "anarlog") -> str:
    """Store a note in the OKTIMAS memory layer under the anarlog namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anarlog_memory_search(query: str, namespace: str = "anarlog", k: int = 3) -> list:
    """Search OKTIMAS memory for anarlog notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anarlog_get_info() -> dict:
    """Return anarlog integration info for discovery/registry."""
    return {
        "name": "anarlog",
        "repo": "https://github.com/fastrepl/anarlog",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANARLOG_AVAILABLE,
        "load_error": _ANARLOG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_anarlog_available",
            "anarlog_memory_add",
            "anarlog_memory_search",
        ],
    }


__all__ = [
    "is_anarlog_available",
    "anarlog_memory_add",
    "anarlog_memory_search",
    "anarlog_get_info",
]

if _ANARLOG_AVAILABLE:
    _logger.info("anarlog adapter configured")
else:
    _logger.debug("anarlog adapter not configured")
