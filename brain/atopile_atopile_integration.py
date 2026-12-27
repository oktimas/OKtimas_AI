"""atopile/atopile integration for OKTIMAS.

atopile/atopile (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/atopile/atopile

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ATOPILE_ATOPILE_URL',)
_ATOPILE_ATOPILE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATOPILE_ATOPILE_ENDPOINT = _val
        break
_ATOPILE_ATOPILE_AVAILABLE = bool(_ATOPILE_ATOPILE_ENDPOINT)
_ATOPILE_ATOPILE_IMPORT_ERROR = None if _ATOPILE_ATOPILE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the atopile/atopile adapter"
)


_logger = logging.getLogger("oktimas.atopile_atopile")


def is_atopile_atopile_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATOPILE_ATOPILE_AVAILABLE


def atopile_atopile_memory_add(text: str, namespace: str = "atopile_atopile") -> str:
    """Store a note in the OKTIMAS memory layer under the atopile/atopile namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atopile_atopile_memory_search(query: str, namespace: str = "atopile_atopile", k: int = 3) -> list:
    """Search OKTIMAS memory for atopile/atopile notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atopile_atopile_get_info() -> dict:
    """Return atopile/atopile integration info for discovery/registry."""
    return {
        "name": "atopile/atopile",
        "repo": "https://github.com/atopile/atopile",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATOPILE_ATOPILE_AVAILABLE,
        "load_error": _ATOPILE_ATOPILE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_atopile_atopile_available",
            "atopile_atopile_memory_add",
            "atopile_atopile_memory_search",
        ],
    }


__all__ = [
    "is_atopile_atopile_available",
    "atopile_atopile_memory_add",
    "atopile_atopile_memory_search",
    "atopile_atopile_get_info",
]

if _ATOPILE_ATOPILE_AVAILABLE:
    _logger.info("atopile/atopile adapter configured")
else:
    _logger.debug("atopile/atopile adapter not configured")
