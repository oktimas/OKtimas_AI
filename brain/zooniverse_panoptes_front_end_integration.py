"""zooniverse/Panoptes-Front-End integration for OKTIMAS.

zooniverse/Panoptes-Front-End (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zooniverse/Panoptes-Front-End

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZOONIVERSE_PANOPTES_FRONT_END_URL',)
_ZOONIVERSE_PANOPTES_FRONT_END_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOONIVERSE_PANOPTES_FRONT_END_ENDPOINT = _val
        break
_ZOONIVERSE_PANOPTES_FRONT_END_AVAILABLE = bool(_ZOONIVERSE_PANOPTES_FRONT_END_ENDPOINT)
_ZOONIVERSE_PANOPTES_FRONT_END_IMPORT_ERROR = None if _ZOONIVERSE_PANOPTES_FRONT_END_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zooniverse/Panoptes-Front-End adapter"
)


_logger = logging.getLogger("oktimas.zooniverse_panoptes_front_end")


def is_zooniverse_panoptes_front_end_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOONIVERSE_PANOPTES_FRONT_END_AVAILABLE


def zooniverse_panoptes_front_end_memory_add(text: str, namespace: str = "zooniverse_panoptes_front_end") -> str:
    """Store a note in the OKTIMAS memory layer under the zooniverse/Panoptes-Front-End namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zooniverse_panoptes_front_end_memory_search(query: str, namespace: str = "zooniverse_panoptes_front_end", k: int = 3) -> list:
    """Search OKTIMAS memory for zooniverse/Panoptes-Front-End notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zooniverse_panoptes_front_end_get_info() -> dict:
    """Return zooniverse/Panoptes-Front-End integration info for discovery/registry."""
    return {
        "name": "zooniverse/Panoptes-Front-End",
        "repo": "https://github.com/zooniverse/Panoptes-Front-End",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOONIVERSE_PANOPTES_FRONT_END_AVAILABLE,
        "load_error": _ZOONIVERSE_PANOPTES_FRONT_END_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zooniverse_panoptes_front_end_available",
            "zooniverse_panoptes_front_end_memory_add",
            "zooniverse_panoptes_front_end_memory_search",
        ],
    }


__all__ = [
    "is_zooniverse_panoptes_front_end_available",
    "zooniverse_panoptes_front_end_memory_add",
    "zooniverse_panoptes_front_end_memory_search",
    "zooniverse_panoptes_front_end_get_info",
]

if _ZOONIVERSE_PANOPTES_FRONT_END_AVAILABLE:
    _logger.info("zooniverse/Panoptes-Front-End adapter configured")
else:
    _logger.debug("zooniverse/Panoptes-Front-End adapter not configured")
