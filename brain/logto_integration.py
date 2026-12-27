"""Logto integration for OKTIMAS.

Logto (unverified) [418] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/logto-io/logto

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LOGTO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOGTO_ENDPOINT = _val
        break
_LOGTO_AVAILABLE = bool(_LOGTO_ENDPOINT)
_LOGTO_IMPORT_ERROR = None if _LOGTO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Logto adapter"
)


_logger = logging.getLogger("oktimas.logto")


def is_logto_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOGTO_AVAILABLE


def logto_memory_add(text: str, namespace: str = "logto") -> str:
    """Store a note in the OKTIMAS memory layer under the Logto namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def logto_memory_search(query: str, namespace: str = "logto", k: int = 3) -> list:
    """Search OKTIMAS memory for Logto notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def logto_get_info() -> dict:
    """Return Logto integration info for discovery/registry."""
    return {
        "name": "Logto",
        "repo": "https://github.com/logto-io/logto",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOGTO_AVAILABLE,
        "load_error": _LOGTO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_logto_available",
            "logto_memory_add",
            "logto_memory_search",
        ],
    }


__all__ = [
    "is_logto_available",
    "logto_memory_add",
    "logto_memory_search",
    "logto_get_info",
]

if _LOGTO_AVAILABLE:
    _logger.info("Logto adapter configured")
else:
    _logger.debug("Logto adapter not configured")
