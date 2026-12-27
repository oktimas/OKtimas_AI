"""euroargodev/argopy integration for OKTIMAS.

euroargodev/argopy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/euroargodev/argopy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EUROARGODEV_ARGOPY_URL',)
_EUROARGODEV_ARGOPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EUROARGODEV_ARGOPY_ENDPOINT = _val
        break
_EUROARGODEV_ARGOPY_AVAILABLE = bool(_EUROARGODEV_ARGOPY_ENDPOINT)
_EUROARGODEV_ARGOPY_IMPORT_ERROR = None if _EUROARGODEV_ARGOPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the euroargodev/argopy adapter"
)


_logger = logging.getLogger("oktimas.euroargodev_argopy")


def is_euroargodev_argopy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EUROARGODEV_ARGOPY_AVAILABLE


def euroargodev_argopy_memory_add(text: str, namespace: str = "euroargodev_argopy") -> str:
    """Store a note in the OKTIMAS memory layer under the euroargodev/argopy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def euroargodev_argopy_memory_search(query: str, namespace: str = "euroargodev_argopy", k: int = 3) -> list:
    """Search OKTIMAS memory for euroargodev/argopy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def euroargodev_argopy_get_info() -> dict:
    """Return euroargodev/argopy integration info for discovery/registry."""
    return {
        "name": "euroargodev/argopy",
        "repo": "https://github.com/euroargodev/argopy",
        "license": "unverified",
        "kind": "adapter",
        "available": _EUROARGODEV_ARGOPY_AVAILABLE,
        "load_error": _EUROARGODEV_ARGOPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_euroargodev_argopy_available",
            "euroargodev_argopy_memory_add",
            "euroargodev_argopy_memory_search",
        ],
    }


__all__ = [
    "is_euroargodev_argopy_available",
    "euroargodev_argopy_memory_add",
    "euroargodev_argopy_memory_search",
    "euroargodev_argopy_get_info",
]

if _EUROARGODEV_ARGOPY_AVAILABLE:
    _logger.info("euroargodev/argopy adapter configured")
else:
    _logger.debug("euroargodev/argopy adapter not configured")
