"""GNOME/shotwell integration for OKTIMAS.

GNOME/shotwell (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GNOME/shotwell

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GNOME_SHOTWELL_URL',)
_GNOME_SHOTWELL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GNOME_SHOTWELL_ENDPOINT = _val
        break
_GNOME_SHOTWELL_AVAILABLE = bool(_GNOME_SHOTWELL_ENDPOINT)
_GNOME_SHOTWELL_IMPORT_ERROR = None if _GNOME_SHOTWELL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GNOME/shotwell adapter"
)


_logger = logging.getLogger("oktimas.gnome_shotwell")


def is_gnome_shotwell_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GNOME_SHOTWELL_AVAILABLE


def gnome_shotwell_memory_add(text: str, namespace: str = "gnome_shotwell") -> str:
    """Store a note in the OKTIMAS memory layer under the GNOME/shotwell namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gnome_shotwell_memory_search(query: str, namespace: str = "gnome_shotwell", k: int = 3) -> list:
    """Search OKTIMAS memory for GNOME/shotwell notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gnome_shotwell_get_info() -> dict:
    """Return GNOME/shotwell integration info for discovery/registry."""
    return {
        "name": "GNOME/shotwell",
        "repo": "https://github.com/GNOME/shotwell",
        "license": "unverified",
        "kind": "adapter",
        "available": _GNOME_SHOTWELL_AVAILABLE,
        "load_error": _GNOME_SHOTWELL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gnome_shotwell_available",
            "gnome_shotwell_memory_add",
            "gnome_shotwell_memory_search",
        ],
    }


__all__ = [
    "is_gnome_shotwell_available",
    "gnome_shotwell_memory_add",
    "gnome_shotwell_memory_search",
    "gnome_shotwell_get_info",
]

if _GNOME_SHOTWELL_AVAILABLE:
    _logger.info("GNOME/shotwell adapter configured")
else:
    _logger.debug("GNOME/shotwell adapter not configured")
