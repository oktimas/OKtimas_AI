"""apostrophecms/apostrophe integration for OKTIMAS.

apostrophecms/apostrophe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apostrophecms/apostrophe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APOSTROPHECMS_APOSTROPHE_URL',)
_APOSTROPHECMS_APOSTROPHE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APOSTROPHECMS_APOSTROPHE_ENDPOINT = _val
        break
_APOSTROPHECMS_APOSTROPHE_AVAILABLE = bool(_APOSTROPHECMS_APOSTROPHE_ENDPOINT)
_APOSTROPHECMS_APOSTROPHE_IMPORT_ERROR = None if _APOSTROPHECMS_APOSTROPHE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the apostrophecms/apostrophe adapter"
)


_logger = logging.getLogger("oktimas.apostrophecms_apostrophe")


def is_apostrophecms_apostrophe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APOSTROPHECMS_APOSTROPHE_AVAILABLE


def apostrophecms_apostrophe_memory_add(text: str, namespace: str = "apostrophecms_apostrophe") -> str:
    """Store a note in the OKTIMAS memory layer under the apostrophecms/apostrophe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apostrophecms_apostrophe_memory_search(query: str, namespace: str = "apostrophecms_apostrophe", k: int = 3) -> list:
    """Search OKTIMAS memory for apostrophecms/apostrophe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apostrophecms_apostrophe_get_info() -> dict:
    """Return apostrophecms/apostrophe integration info for discovery/registry."""
    return {
        "name": "apostrophecms/apostrophe",
        "repo": "https://github.com/apostrophecms/apostrophe",
        "license": "unverified",
        "kind": "adapter",
        "available": _APOSTROPHECMS_APOSTROPHE_AVAILABLE,
        "load_error": _APOSTROPHECMS_APOSTROPHE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apostrophecms_apostrophe_available",
            "apostrophecms_apostrophe_memory_add",
            "apostrophecms_apostrophe_memory_search",
        ],
    }


__all__ = [
    "is_apostrophecms_apostrophe_available",
    "apostrophecms_apostrophe_memory_add",
    "apostrophecms_apostrophe_memory_search",
    "apostrophecms_apostrophe_get_info",
]

if _APOSTROPHECMS_APOSTROPHE_AVAILABLE:
    _logger.info("apostrophecms/apostrophe adapter configured")
else:
    _logger.debug("apostrophecms/apostrophe adapter not configured")
