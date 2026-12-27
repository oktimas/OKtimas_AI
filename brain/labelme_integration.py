"""labelme integration for OKTIMAS.

labelme (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wkentaro/labelme

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LABELME_URL',)
_LABELME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LABELME_ENDPOINT = _val
        break
_LABELME_AVAILABLE = bool(_LABELME_ENDPOINT)
_LABELME_IMPORT_ERROR = None if _LABELME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the labelme adapter"
)


_logger = logging.getLogger("oktimas.labelme")


def is_labelme_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LABELME_AVAILABLE


def labelme_memory_add(text: str, namespace: str = "labelme") -> str:
    """Store a note in the OKTIMAS memory layer under the labelme namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def labelme_memory_search(query: str, namespace: str = "labelme", k: int = 3) -> list:
    """Search OKTIMAS memory for labelme notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def labelme_get_info() -> dict:
    """Return labelme integration info for discovery/registry."""
    return {
        "name": "labelme",
        "repo": "https://github.com/wkentaro/labelme",
        "license": "unverified",
        "kind": "adapter",
        "available": _LABELME_AVAILABLE,
        "load_error": _LABELME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_labelme_available",
            "labelme_memory_add",
            "labelme_memory_search",
        ],
    }


__all__ = [
    "is_labelme_available",
    "labelme_memory_add",
    "labelme_memory_search",
    "labelme_get_info",
]

if _LABELME_AVAILABLE:
    _logger.info("labelme adapter configured")
else:
    _logger.debug("labelme adapter not configured")
