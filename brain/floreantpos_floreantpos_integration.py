"""floreantpos/floreantpos integration for OKTIMAS.

floreantpos/floreantpos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/floreantpos/floreantpos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLOREANTPOS_FLOREANTPOS_URL',)
_FLOREANTPOS_FLOREANTPOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLOREANTPOS_FLOREANTPOS_ENDPOINT = _val
        break
_FLOREANTPOS_FLOREANTPOS_AVAILABLE = bool(_FLOREANTPOS_FLOREANTPOS_ENDPOINT)
_FLOREANTPOS_FLOREANTPOS_IMPORT_ERROR = None if _FLOREANTPOS_FLOREANTPOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the floreantpos/floreantpos adapter"
)


_logger = logging.getLogger("oktimas.floreantpos_floreantpos")


def is_floreantpos_floreantpos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLOREANTPOS_FLOREANTPOS_AVAILABLE


def floreantpos_floreantpos_memory_add(text: str, namespace: str = "floreantpos_floreantpos") -> str:
    """Store a note in the OKTIMAS memory layer under the floreantpos/floreantpos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def floreantpos_floreantpos_memory_search(query: str, namespace: str = "floreantpos_floreantpos", k: int = 3) -> list:
    """Search OKTIMAS memory for floreantpos/floreantpos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def floreantpos_floreantpos_get_info() -> dict:
    """Return floreantpos/floreantpos integration info for discovery/registry."""
    return {
        "name": "floreantpos/floreantpos",
        "repo": "https://github.com/floreantpos/floreantpos",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLOREANTPOS_FLOREANTPOS_AVAILABLE,
        "load_error": _FLOREANTPOS_FLOREANTPOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_floreantpos_floreantpos_available",
            "floreantpos_floreantpos_memory_add",
            "floreantpos_floreantpos_memory_search",
        ],
    }


__all__ = [
    "is_floreantpos_floreantpos_available",
    "floreantpos_floreantpos_memory_add",
    "floreantpos_floreantpos_memory_search",
    "floreantpos_floreantpos_get_info",
]

if _FLOREANTPOS_FLOREANTPOS_AVAILABLE:
    _logger.info("floreantpos/floreantpos adapter configured")
else:
    _logger.debug("floreantpos/floreantpos adapter not configured")
