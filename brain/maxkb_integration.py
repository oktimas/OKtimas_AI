"""MaxKB integration for OKTIMAS.

MaxKB (unverified) [309] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/1Panel-dev/MaxKB

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAXKB_URL',)
_MAXKB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAXKB_ENDPOINT = _val
        break
_MAXKB_AVAILABLE = bool(_MAXKB_ENDPOINT)
_MAXKB_IMPORT_ERROR = None if _MAXKB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MaxKB adapter"
)


_logger = logging.getLogger("oktimas.maxkb")


def is_maxkb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAXKB_AVAILABLE


def maxkb_memory_add(text: str, namespace: str = "maxkb") -> str:
    """Store a note in the OKTIMAS memory layer under the MaxKB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maxkb_memory_search(query: str, namespace: str = "maxkb", k: int = 3) -> list:
    """Search OKTIMAS memory for MaxKB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maxkb_get_info() -> dict:
    """Return MaxKB integration info for discovery/registry."""
    return {
        "name": "MaxKB",
        "repo": "https://github.com/1Panel-dev/MaxKB",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAXKB_AVAILABLE,
        "load_error": _MAXKB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maxkb_available",
            "maxkb_memory_add",
            "maxkb_memory_search",
        ],
    }


__all__ = [
    "is_maxkb_available",
    "maxkb_memory_add",
    "maxkb_memory_search",
    "maxkb_get_info",
]

if _MAXKB_AVAILABLE:
    _logger.info("MaxKB adapter configured")
else:
    _logger.debug("MaxKB adapter not configured")
