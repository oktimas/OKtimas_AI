"""usgs/trigrs integration for OKTIMAS.

usgs/trigrs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/usgs/trigrs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('USGS_TRIGRS_URL',)
_USGS_TRIGRS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _USGS_TRIGRS_ENDPOINT = _val
        break
_USGS_TRIGRS_AVAILABLE = bool(_USGS_TRIGRS_ENDPOINT)
_USGS_TRIGRS_IMPORT_ERROR = None if _USGS_TRIGRS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the usgs/trigrs adapter"
)


_logger = logging.getLogger("oktimas.usgs_trigrs")


def is_usgs_trigrs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _USGS_TRIGRS_AVAILABLE


def usgs_trigrs_memory_add(text: str, namespace: str = "usgs_trigrs") -> str:
    """Store a note in the OKTIMAS memory layer under the usgs/trigrs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def usgs_trigrs_memory_search(query: str, namespace: str = "usgs_trigrs", k: int = 3) -> list:
    """Search OKTIMAS memory for usgs/trigrs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def usgs_trigrs_get_info() -> dict:
    """Return usgs/trigrs integration info for discovery/registry."""
    return {
        "name": "usgs/trigrs",
        "repo": "https://github.com/usgs/trigrs",
        "license": "unverified",
        "kind": "adapter",
        "available": _USGS_TRIGRS_AVAILABLE,
        "load_error": _USGS_TRIGRS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_usgs_trigrs_available",
            "usgs_trigrs_memory_add",
            "usgs_trigrs_memory_search",
        ],
    }


__all__ = [
    "is_usgs_trigrs_available",
    "usgs_trigrs_memory_add",
    "usgs_trigrs_memory_search",
    "usgs_trigrs_get_info",
]

if _USGS_TRIGRS_AVAILABLE:
    _logger.info("usgs/trigrs adapter configured")
else:
    _logger.debug("usgs/trigrs adapter not configured")
