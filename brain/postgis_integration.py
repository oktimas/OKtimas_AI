"""PostGIS integration for OKTIMAS.

PostGIS (unverified) [781] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/postgis/postgis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_POSTGIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POSTGIS_ENDPOINT = _val
        break
_POSTGIS_AVAILABLE = bool(_POSTGIS_ENDPOINT)
_POSTGIS_IMPORT_ERROR = None if _POSTGIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PostGIS adapter"
)


_logger = logging.getLogger("oktimas.postgis")


def is_postgis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POSTGIS_AVAILABLE


def postgis_memory_add(text: str, namespace: str = "postgis") -> str:
    """Store a note in the OKTIMAS memory layer under the PostGIS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def postgis_memory_search(query: str, namespace: str = "postgis", k: int = 3) -> list:
    """Search OKTIMAS memory for PostGIS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def postgis_get_info() -> dict:
    """Return PostGIS integration info for discovery/registry."""
    return {
        "name": "PostGIS",
        "repo": "https://github.com/postgis/postgis",
        "license": "unverified",
        "kind": "adapter",
        "available": _POSTGIS_AVAILABLE,
        "load_error": _POSTGIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_postgis_available",
            "postgis_memory_add",
            "postgis_memory_search",
        ],
    }


__all__ = [
    "is_postgis_available",
    "postgis_memory_add",
    "postgis_memory_search",
    "postgis_get_info",
]

if _POSTGIS_AVAILABLE:
    _logger.info("PostGIS adapter configured")
else:
    _logger.debug("PostGIS adapter not configured")
