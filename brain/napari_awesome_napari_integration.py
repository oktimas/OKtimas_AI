"""napari/awesome-napari integration for OKTIMAS.

napari/awesome-napari (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/napari/awesome-napari

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NAPARI_AWESOME_NAPARI_URL',)
_NAPARI_AWESOME_NAPARI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NAPARI_AWESOME_NAPARI_ENDPOINT = _val
        break
_NAPARI_AWESOME_NAPARI_AVAILABLE = bool(_NAPARI_AWESOME_NAPARI_ENDPOINT)
_NAPARI_AWESOME_NAPARI_IMPORT_ERROR = None if _NAPARI_AWESOME_NAPARI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the napari/awesome-napari adapter"
)


_logger = logging.getLogger("oktimas.napari_awesome_napari")


def is_napari_awesome_napari_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NAPARI_AWESOME_NAPARI_AVAILABLE


def napari_awesome_napari_memory_add(text: str, namespace: str = "napari_awesome_napari") -> str:
    """Store a note in the OKTIMAS memory layer under the napari/awesome-napari namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def napari_awesome_napari_memory_search(query: str, namespace: str = "napari_awesome_napari", k: int = 3) -> list:
    """Search OKTIMAS memory for napari/awesome-napari notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def napari_awesome_napari_get_info() -> dict:
    """Return napari/awesome-napari integration info for discovery/registry."""
    return {
        "name": "napari/awesome-napari",
        "repo": "https://github.com/napari/awesome-napari",
        "license": "unverified",
        "kind": "adapter",
        "available": _NAPARI_AWESOME_NAPARI_AVAILABLE,
        "load_error": _NAPARI_AWESOME_NAPARI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_napari_awesome_napari_available",
            "napari_awesome_napari_memory_add",
            "napari_awesome_napari_memory_search",
        ],
    }


__all__ = [
    "is_napari_awesome_napari_available",
    "napari_awesome_napari_memory_add",
    "napari_awesome_napari_memory_search",
    "napari_awesome_napari_get_info",
]

if _NAPARI_AWESOME_NAPARI_AVAILABLE:
    _logger.info("napari/awesome-napari adapter configured")
else:
    _logger.debug("napari/awesome-napari adapter not configured")
