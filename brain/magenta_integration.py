"""magenta integration for OKTIMAS.

magenta (unverified) [1418] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/magenta/magenta

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MAGENTA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGENTA_ENDPOINT = _val
        break
_MAGENTA_AVAILABLE = bool(_MAGENTA_ENDPOINT)
_MAGENTA_IMPORT_ERROR = None if _MAGENTA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the magenta adapter"
)


_logger = logging.getLogger("oktimas.magenta")


def is_magenta_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGENTA_AVAILABLE


def magenta_memory_add(text: str, namespace: str = "magenta") -> str:
    """Store a note in the OKTIMAS memory layer under the magenta namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magenta_memory_search(query: str, namespace: str = "magenta", k: int = 3) -> list:
    """Search OKTIMAS memory for magenta notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magenta_get_info() -> dict:
    """Return magenta integration info for discovery/registry."""
    return {
        "name": "magenta",
        "repo": "https://github.com/magenta/magenta",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAGENTA_AVAILABLE,
        "load_error": _MAGENTA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magenta_available",
            "magenta_memory_add",
            "magenta_memory_search",
        ],
    }


__all__ = [
    "is_magenta_available",
    "magenta_memory_add",
    "magenta_memory_search",
    "magenta_get_info",
]

if _MAGENTA_AVAILABLE:
    _logger.info("magenta adapter configured")
else:
    _logger.debug("magenta adapter not configured")
