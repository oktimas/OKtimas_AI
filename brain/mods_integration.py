"""Mods integration for OKTIMAS.

Mods (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/charmbracelet/mods

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MODS_URL',)
_MODS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MODS_ENDPOINT = _val
        break
_MODS_AVAILABLE = bool(_MODS_ENDPOINT)
_MODS_IMPORT_ERROR = None if _MODS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mods adapter"
)


_logger = logging.getLogger("oktimas.mods")


def is_mods_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MODS_AVAILABLE


def mods_memory_add(text: str, namespace: str = "mods") -> str:
    """Store a note in the OKTIMAS memory layer under the Mods namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mods_memory_search(query: str, namespace: str = "mods", k: int = 3) -> list:
    """Search OKTIMAS memory for Mods notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mods_get_info() -> dict:
    """Return Mods integration info for discovery/registry."""
    return {
        "name": "Mods",
        "repo": "https://github.com/charmbracelet/mods",
        "license": "unverified",
        "kind": "adapter",
        "available": _MODS_AVAILABLE,
        "load_error": _MODS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mods_available",
            "mods_memory_add",
            "mods_memory_search",
        ],
    }


__all__ = [
    "is_mods_available",
    "mods_memory_add",
    "mods_memory_search",
    "mods_get_info",
]

if _MODS_AVAILABLE:
    _logger.info("Mods adapter configured")
else:
    _logger.debug("Mods adapter not configured")
