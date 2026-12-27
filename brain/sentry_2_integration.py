"""Sentry integration for OKTIMAS.

Sentry (unverified) [1183] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getsentry/sentry

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SENTRY_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SENTRY_2_ENDPOINT = _val
        break
_SENTRY_2_AVAILABLE = bool(_SENTRY_2_ENDPOINT)
_SENTRY_2_IMPORT_ERROR = None if _SENTRY_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sentry adapter"
)


_logger = logging.getLogger("oktimas.sentry_2")


def is_sentry_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SENTRY_2_AVAILABLE


def sentry_2_memory_add(text: str, namespace: str = "sentry_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Sentry namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sentry_2_memory_search(query: str, namespace: str = "sentry_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Sentry notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sentry_2_get_info() -> dict:
    """Return Sentry integration info for discovery/registry."""
    return {
        "name": "Sentry",
        "repo": "https://github.com/getsentry/sentry",
        "license": "unverified",
        "kind": "adapter",
        "available": _SENTRY_2_AVAILABLE,
        "load_error": _SENTRY_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sentry_2_available",
            "sentry_2_memory_add",
            "sentry_2_memory_search",
        ],
    }


__all__ = [
    "is_sentry_2_available",
    "sentry_2_memory_add",
    "sentry_2_memory_search",
    "sentry_2_get_info",
]

if _SENTRY_2_AVAILABLE:
    _logger.info("Sentry adapter configured")
else:
    _logger.debug("Sentry adapter not configured")
