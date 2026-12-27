"""pterodactyl/wings integration for OKTIMAS.

pterodactyl/wings (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pterodactyl/wings

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PTERODACTYL_WINGS_URL',)
_PTERODACTYL_WINGS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PTERODACTYL_WINGS_ENDPOINT = _val
        break
_PTERODACTYL_WINGS_AVAILABLE = bool(_PTERODACTYL_WINGS_ENDPOINT)
_PTERODACTYL_WINGS_IMPORT_ERROR = None if _PTERODACTYL_WINGS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pterodactyl/wings adapter"
)


_logger = logging.getLogger("oktimas.pterodactyl_wings")


def is_pterodactyl_wings_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PTERODACTYL_WINGS_AVAILABLE


def pterodactyl_wings_memory_add(text: str, namespace: str = "pterodactyl_wings") -> str:
    """Store a note in the OKTIMAS memory layer under the pterodactyl/wings namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pterodactyl_wings_memory_search(query: str, namespace: str = "pterodactyl_wings", k: int = 3) -> list:
    """Search OKTIMAS memory for pterodactyl/wings notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pterodactyl_wings_get_info() -> dict:
    """Return pterodactyl/wings integration info for discovery/registry."""
    return {
        "name": "pterodactyl/wings",
        "repo": "https://github.com/pterodactyl/wings",
        "license": "unverified",
        "kind": "adapter",
        "available": _PTERODACTYL_WINGS_AVAILABLE,
        "load_error": _PTERODACTYL_WINGS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pterodactyl_wings_available",
            "pterodactyl_wings_memory_add",
            "pterodactyl_wings_memory_search",
        ],
    }


__all__ = [
    "is_pterodactyl_wings_available",
    "pterodactyl_wings_memory_add",
    "pterodactyl_wings_memory_search",
    "pterodactyl_wings_get_info",
]

if _PTERODACTYL_WINGS_AVAILABLE:
    _logger.info("pterodactyl/wings adapter configured")
else:
    _logger.debug("pterodactyl/wings adapter not configured")
