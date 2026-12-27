"""ELMFIRE/ELMFIRE integration for OKTIMAS.

ELMFIRE/ELMFIRE (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ELMFIRE/ELMFIRE

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELMFIRE_ELMFIRE_URL',)
_ELMFIRE_ELMFIRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELMFIRE_ELMFIRE_ENDPOINT = _val
        break
_ELMFIRE_ELMFIRE_AVAILABLE = bool(_ELMFIRE_ELMFIRE_ENDPOINT)
_ELMFIRE_ELMFIRE_IMPORT_ERROR = None if _ELMFIRE_ELMFIRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ELMFIRE/ELMFIRE adapter"
)


_logger = logging.getLogger("oktimas.elmfire_elmfire")


def is_elmfire_elmfire_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELMFIRE_ELMFIRE_AVAILABLE


def elmfire_elmfire_memory_add(text: str, namespace: str = "elmfire_elmfire") -> str:
    """Store a note in the OKTIMAS memory layer under the ELMFIRE/ELMFIRE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elmfire_elmfire_memory_search(query: str, namespace: str = "elmfire_elmfire", k: int = 3) -> list:
    """Search OKTIMAS memory for ELMFIRE/ELMFIRE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elmfire_elmfire_get_info() -> dict:
    """Return ELMFIRE/ELMFIRE integration info for discovery/registry."""
    return {
        "name": "ELMFIRE/ELMFIRE",
        "repo": "https://github.com/ELMFIRE/ELMFIRE",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELMFIRE_ELMFIRE_AVAILABLE,
        "load_error": _ELMFIRE_ELMFIRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elmfire_elmfire_available",
            "elmfire_elmfire_memory_add",
            "elmfire_elmfire_memory_search",
        ],
    }


__all__ = [
    "is_elmfire_elmfire_available",
    "elmfire_elmfire_memory_add",
    "elmfire_elmfire_memory_search",
    "elmfire_elmfire_get_info",
]

if _ELMFIRE_ELMFIRE_AVAILABLE:
    _logger.info("ELMFIRE/ELMFIRE adapter configured")
else:
    _logger.debug("ELMFIRE/ELMFIRE adapter not configured")
