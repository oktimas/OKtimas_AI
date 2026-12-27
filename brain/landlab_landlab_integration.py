"""landlab/landlab integration for OKTIMAS.

landlab/landlab (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/landlab/landlab

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANDLAB_LANDLAB_URL',)
_LANDLAB_LANDLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANDLAB_LANDLAB_ENDPOINT = _val
        break
_LANDLAB_LANDLAB_AVAILABLE = bool(_LANDLAB_LANDLAB_ENDPOINT)
_LANDLAB_LANDLAB_IMPORT_ERROR = None if _LANDLAB_LANDLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the landlab/landlab adapter"
)


_logger = logging.getLogger("oktimas.landlab_landlab")


def is_landlab_landlab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANDLAB_LANDLAB_AVAILABLE


def landlab_landlab_memory_add(text: str, namespace: str = "landlab_landlab") -> str:
    """Store a note in the OKTIMAS memory layer under the landlab/landlab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def landlab_landlab_memory_search(query: str, namespace: str = "landlab_landlab", k: int = 3) -> list:
    """Search OKTIMAS memory for landlab/landlab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def landlab_landlab_get_info() -> dict:
    """Return landlab/landlab integration info for discovery/registry."""
    return {
        "name": "landlab/landlab",
        "repo": "https://github.com/landlab/landlab",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANDLAB_LANDLAB_AVAILABLE,
        "load_error": _LANDLAB_LANDLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_landlab_landlab_available",
            "landlab_landlab_memory_add",
            "landlab_landlab_memory_search",
        ],
    }


__all__ = [
    "is_landlab_landlab_available",
    "landlab_landlab_memory_add",
    "landlab_landlab_memory_search",
    "landlab_landlab_get_info",
]

if _LANDLAB_LANDLAB_AVAILABLE:
    _logger.info("landlab/landlab adapter configured")
else:
    _logger.debug("landlab/landlab adapter not configured")
