"""topaz integration for OKTIMAS.

topaz (unverified) [1454] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aserto-dev/topaz

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TOPAZ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOPAZ_ENDPOINT = _val
        break
_TOPAZ_AVAILABLE = bool(_TOPAZ_ENDPOINT)
_TOPAZ_IMPORT_ERROR = None if _TOPAZ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the topaz adapter"
)


_logger = logging.getLogger("oktimas.topaz")


def is_topaz_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOPAZ_AVAILABLE


def topaz_memory_add(text: str, namespace: str = "topaz") -> str:
    """Store a note in the OKTIMAS memory layer under the topaz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def topaz_memory_search(query: str, namespace: str = "topaz", k: int = 3) -> list:
    """Search OKTIMAS memory for topaz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def topaz_get_info() -> dict:
    """Return topaz integration info for discovery/registry."""
    return {
        "name": "topaz",
        "repo": "https://github.com/aserto-dev/topaz",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOPAZ_AVAILABLE,
        "load_error": _TOPAZ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_topaz_available",
            "topaz_memory_add",
            "topaz_memory_search",
        ],
    }


__all__ = [
    "is_topaz_available",
    "topaz_memory_add",
    "topaz_memory_search",
    "topaz_get_info",
]

if _TOPAZ_AVAILABLE:
    _logger.info("topaz adapter configured")
else:
    _logger.debug("topaz adapter not configured")
