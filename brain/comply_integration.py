"""strongdm-comply integration for OKTIMAS.

strongdm-comply (unverified) [1588] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/strongdm/comply

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COMPLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMPLY_ENDPOINT = _val
        break
_COMPLY_AVAILABLE = bool(_COMPLY_ENDPOINT)
_COMPLY_IMPORT_ERROR = None if _COMPLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the strongdm-comply adapter"
)


_logger = logging.getLogger("oktimas.comply")


def is_comply_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMPLY_AVAILABLE


def comply_memory_add(text: str, namespace: str = "comply") -> str:
    """Store a note in the OKTIMAS memory layer under the strongdm-comply namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def comply_memory_search(query: str, namespace: str = "comply", k: int = 3) -> list:
    """Search OKTIMAS memory for strongdm-comply notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def comply_get_info() -> dict:
    """Return strongdm-comply integration info for discovery/registry."""
    return {
        "name": "strongdm-comply",
        "repo": "https://github.com/strongdm/comply",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMPLY_AVAILABLE,
        "load_error": _COMPLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_comply_available",
            "comply_memory_add",
            "comply_memory_search",
        ],
    }


__all__ = [
    "is_comply_available",
    "comply_memory_add",
    "comply_memory_search",
    "comply_get_info",
]

if _COMPLY_AVAILABLE:
    _logger.info("strongdm-comply adapter configured")
else:
    _logger.debug("strongdm-comply adapter not configured")
