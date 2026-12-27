"""gptrpg integration for OKTIMAS.

gptrpg (unverified) [21] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dzoba/gptrpg

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPTRPG_URL',)
_GPTRPG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPTRPG_ENDPOINT = _val
        break
_GPTRPG_AVAILABLE = bool(_GPTRPG_ENDPOINT)
_GPTRPG_IMPORT_ERROR = None if _GPTRPG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gptrpg adapter"
)


_logger = logging.getLogger("oktimas.gptrpg")


def is_gptrpg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPTRPG_AVAILABLE


def gptrpg_memory_add(text: str, namespace: str = "gptrpg") -> str:
    """Store a note in the OKTIMAS memory layer under the gptrpg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gptrpg_memory_search(query: str, namespace: str = "gptrpg", k: int = 3) -> list:
    """Search OKTIMAS memory for gptrpg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gptrpg_get_info() -> dict:
    """Return gptrpg integration info for discovery/registry."""
    return {
        "name": "gptrpg",
        "repo": "https://github.com/dzoba/gptrpg",
        "license": "unverified",
        "kind": "adapter",
        "available": _GPTRPG_AVAILABLE,
        "load_error": _GPTRPG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gptrpg_available",
            "gptrpg_memory_add",
            "gptrpg_memory_search",
        ],
    }


__all__ = [
    "is_gptrpg_available",
    "gptrpg_memory_add",
    "gptrpg_memory_search",
    "gptrpg_get_info",
]

if _GPTRPG_AVAILABLE:
    _logger.info("gptrpg adapter configured")
else:
    _logger.debug("gptrpg adapter not configured")
