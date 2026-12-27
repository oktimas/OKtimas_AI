"""baltrad/baltrad-db integration for OKTIMAS.

baltrad/baltrad-db (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/baltrad/baltrad-db

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BALTRAD_BALTRAD_DB_URL',)
_BALTRAD_BALTRAD_DB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BALTRAD_BALTRAD_DB_ENDPOINT = _val
        break
_BALTRAD_BALTRAD_DB_AVAILABLE = bool(_BALTRAD_BALTRAD_DB_ENDPOINT)
_BALTRAD_BALTRAD_DB_IMPORT_ERROR = None if _BALTRAD_BALTRAD_DB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the baltrad/baltrad-db adapter"
)


_logger = logging.getLogger("oktimas.baltrad_baltrad_db")


def is_baltrad_baltrad_db_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BALTRAD_BALTRAD_DB_AVAILABLE


def baltrad_baltrad_db_memory_add(text: str, namespace: str = "baltrad_baltrad_db") -> str:
    """Store a note in the OKTIMAS memory layer under the baltrad/baltrad-db namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def baltrad_baltrad_db_memory_search(query: str, namespace: str = "baltrad_baltrad_db", k: int = 3) -> list:
    """Search OKTIMAS memory for baltrad/baltrad-db notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def baltrad_baltrad_db_get_info() -> dict:
    """Return baltrad/baltrad-db integration info for discovery/registry."""
    return {
        "name": "baltrad/baltrad-db",
        "repo": "https://github.com/baltrad/baltrad-db",
        "license": "unverified",
        "kind": "adapter",
        "available": _BALTRAD_BALTRAD_DB_AVAILABLE,
        "load_error": _BALTRAD_BALTRAD_DB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_baltrad_baltrad_db_available",
            "baltrad_baltrad_db_memory_add",
            "baltrad_baltrad_db_memory_search",
        ],
    }


__all__ = [
    "is_baltrad_baltrad_db_available",
    "baltrad_baltrad_db_memory_add",
    "baltrad_baltrad_db_memory_search",
    "baltrad_baltrad_db_get_info",
]

if _BALTRAD_BALTRAD_DB_AVAILABLE:
    _logger.info("baltrad/baltrad-db adapter configured")
else:
    _logger.debug("baltrad/baltrad-db adapter not configured")
