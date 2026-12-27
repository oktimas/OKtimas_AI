"""frePPLe integration for OKTIMAS.

Production planning REST API (license verify karo).
https://github.com/frePPLe/frepple

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREPPLE_BASE_URL',)
_FREPPLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREPPLE_ENDPOINT = _val
        break
_FREPPLE_AVAILABLE = bool(_FREPPLE_ENDPOINT)
_FREPPLE_IMPORT_ERROR = None if _FREPPLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the frePPLe adapter"
)


_logger = logging.getLogger("oktimas.frepple")


def is_frepple_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREPPLE_AVAILABLE


def frepple_memory_add(text: str, namespace: str = "frepple") -> str:
    """Store a note in the OKTIMAS memory layer under the frePPLe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def frepple_memory_search(query: str, namespace: str = "frepple", k: int = 3) -> list:
    """Search OKTIMAS memory for frePPLe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def frepple_get_info() -> dict:
    """Return frePPLe integration info for discovery/registry."""
    return {
        "name": "frePPLe",
        "repo": "https://github.com/frePPLe/frepple",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREPPLE_AVAILABLE,
        "load_error": _FREPPLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_frepple_available",
            "frepple_memory_add",
            "frepple_memory_search",
        ],
    }


__all__ = [
    "is_frepple_available",
    "frepple_memory_add",
    "frepple_memory_search",
    "frepple_get_info",
]

if _FREPPLE_AVAILABLE:
    _logger.info("frePPLe adapter configured")
else:
    _logger.debug("frePPLe adapter not configured")
