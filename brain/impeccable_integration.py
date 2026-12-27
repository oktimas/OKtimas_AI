"""impeccable integration for OKTIMAS.

impeccable (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pbakaus/impeccable

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IMPECCABLE_URL',)
_IMPECCABLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IMPECCABLE_ENDPOINT = _val
        break
_IMPECCABLE_AVAILABLE = bool(_IMPECCABLE_ENDPOINT)
_IMPECCABLE_IMPORT_ERROR = None if _IMPECCABLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the impeccable adapter"
)


_logger = logging.getLogger("oktimas.impeccable")


def is_impeccable_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IMPECCABLE_AVAILABLE


def impeccable_memory_add(text: str, namespace: str = "impeccable") -> str:
    """Store a note in the OKTIMAS memory layer under the impeccable namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def impeccable_memory_search(query: str, namespace: str = "impeccable", k: int = 3) -> list:
    """Search OKTIMAS memory for impeccable notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def impeccable_get_info() -> dict:
    """Return impeccable integration info for discovery/registry."""
    return {
        "name": "impeccable",
        "repo": "https://github.com/pbakaus/impeccable",
        "license": "unverified",
        "kind": "adapter",
        "available": _IMPECCABLE_AVAILABLE,
        "load_error": _IMPECCABLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_impeccable_available",
            "impeccable_memory_add",
            "impeccable_memory_search",
        ],
    }


__all__ = [
    "is_impeccable_available",
    "impeccable_memory_add",
    "impeccable_memory_search",
    "impeccable_get_info",
]

if _IMPECCABLE_AVAILABLE:
    _logger.info("impeccable adapter configured")
else:
    _logger.debug("impeccable adapter not configured")
