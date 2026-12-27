"""zooniverse/Panoptes integration for OKTIMAS.

zooniverse/Panoptes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zooniverse/Panoptes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZOONIVERSE_PANOPTES_URL',)
_ZOONIVERSE_PANOPTES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOONIVERSE_PANOPTES_ENDPOINT = _val
        break
_ZOONIVERSE_PANOPTES_AVAILABLE = bool(_ZOONIVERSE_PANOPTES_ENDPOINT)
_ZOONIVERSE_PANOPTES_IMPORT_ERROR = None if _ZOONIVERSE_PANOPTES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zooniverse/Panoptes adapter"
)


_logger = logging.getLogger("oktimas.zooniverse_panoptes")


def is_zooniverse_panoptes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOONIVERSE_PANOPTES_AVAILABLE


def zooniverse_panoptes_memory_add(text: str, namespace: str = "zooniverse_panoptes") -> str:
    """Store a note in the OKTIMAS memory layer under the zooniverse/Panoptes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zooniverse_panoptes_memory_search(query: str, namespace: str = "zooniverse_panoptes", k: int = 3) -> list:
    """Search OKTIMAS memory for zooniverse/Panoptes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zooniverse_panoptes_get_info() -> dict:
    """Return zooniverse/Panoptes integration info for discovery/registry."""
    return {
        "name": "zooniverse/Panoptes",
        "repo": "https://github.com/zooniverse/Panoptes",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOONIVERSE_PANOPTES_AVAILABLE,
        "load_error": _ZOONIVERSE_PANOPTES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zooniverse_panoptes_available",
            "zooniverse_panoptes_memory_add",
            "zooniverse_panoptes_memory_search",
        ],
    }


__all__ = [
    "is_zooniverse_panoptes_available",
    "zooniverse_panoptes_memory_add",
    "zooniverse_panoptes_memory_search",
    "zooniverse_panoptes_get_info",
]

if _ZOONIVERSE_PANOPTES_AVAILABLE:
    _logger.info("zooniverse/Panoptes adapter configured")
else:
    _logger.debug("zooniverse/Panoptes adapter not configured")
