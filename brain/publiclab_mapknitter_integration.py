"""publiclab/mapknitter integration for OKTIMAS.

publiclab/mapknitter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/publiclab/mapknitter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PUBLICLAB_MAPKNITTER_URL',)
_PUBLICLAB_MAPKNITTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PUBLICLAB_MAPKNITTER_ENDPOINT = _val
        break
_PUBLICLAB_MAPKNITTER_AVAILABLE = bool(_PUBLICLAB_MAPKNITTER_ENDPOINT)
_PUBLICLAB_MAPKNITTER_IMPORT_ERROR = None if _PUBLICLAB_MAPKNITTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the publiclab/mapknitter adapter"
)


_logger = logging.getLogger("oktimas.publiclab_mapknitter")


def is_publiclab_mapknitter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PUBLICLAB_MAPKNITTER_AVAILABLE


def publiclab_mapknitter_memory_add(text: str, namespace: str = "publiclab_mapknitter") -> str:
    """Store a note in the OKTIMAS memory layer under the publiclab/mapknitter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def publiclab_mapknitter_memory_search(query: str, namespace: str = "publiclab_mapknitter", k: int = 3) -> list:
    """Search OKTIMAS memory for publiclab/mapknitter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def publiclab_mapknitter_get_info() -> dict:
    """Return publiclab/mapknitter integration info for discovery/registry."""
    return {
        "name": "publiclab/mapknitter",
        "repo": "https://github.com/publiclab/mapknitter",
        "license": "unverified",
        "kind": "adapter",
        "available": _PUBLICLAB_MAPKNITTER_AVAILABLE,
        "load_error": _PUBLICLAB_MAPKNITTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_publiclab_mapknitter_available",
            "publiclab_mapknitter_memory_add",
            "publiclab_mapknitter_memory_search",
        ],
    }


__all__ = [
    "is_publiclab_mapknitter_available",
    "publiclab_mapknitter_memory_add",
    "publiclab_mapknitter_memory_search",
    "publiclab_mapknitter_get_info",
]

if _PUBLICLAB_MAPKNITTER_AVAILABLE:
    _logger.info("publiclab/mapknitter adapter configured")
else:
    _logger.debug("publiclab/mapknitter adapter not configured")
