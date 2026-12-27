"""myroms/roms integration for OKTIMAS.

myroms/roms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/myroms/roms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MYROMS_ROMS_URL',)
_MYROMS_ROMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MYROMS_ROMS_ENDPOINT = _val
        break
_MYROMS_ROMS_AVAILABLE = bool(_MYROMS_ROMS_ENDPOINT)
_MYROMS_ROMS_IMPORT_ERROR = None if _MYROMS_ROMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the myroms/roms adapter"
)


_logger = logging.getLogger("oktimas.myroms_roms")


def is_myroms_roms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MYROMS_ROMS_AVAILABLE


def myroms_roms_memory_add(text: str, namespace: str = "myroms_roms") -> str:
    """Store a note in the OKTIMAS memory layer under the myroms/roms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def myroms_roms_memory_search(query: str, namespace: str = "myroms_roms", k: int = 3) -> list:
    """Search OKTIMAS memory for myroms/roms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def myroms_roms_get_info() -> dict:
    """Return myroms/roms integration info for discovery/registry."""
    return {
        "name": "myroms/roms",
        "repo": "https://github.com/myroms/roms",
        "license": "unverified",
        "kind": "adapter",
        "available": _MYROMS_ROMS_AVAILABLE,
        "load_error": _MYROMS_ROMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_myroms_roms_available",
            "myroms_roms_memory_add",
            "myroms_roms_memory_search",
        ],
    }


__all__ = [
    "is_myroms_roms_available",
    "myroms_roms_memory_add",
    "myroms_roms_memory_search",
    "myroms_roms_get_info",
]

if _MYROMS_ROMS_AVAILABLE:
    _logger.info("myroms/roms adapter configured")
else:
    _logger.debug("myroms/roms adapter not configured")
