"""owid/etl integration for OKTIMAS.

owid/etl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/owid/etl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OWID_ETL_URL',)
_OWID_ETL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OWID_ETL_ENDPOINT = _val
        break
_OWID_ETL_AVAILABLE = bool(_OWID_ETL_ENDPOINT)
_OWID_ETL_IMPORT_ERROR = None if _OWID_ETL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the owid/etl adapter"
)


_logger = logging.getLogger("oktimas.owid_etl")


def is_owid_etl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OWID_ETL_AVAILABLE


def owid_etl_memory_add(text: str, namespace: str = "owid_etl") -> str:
    """Store a note in the OKTIMAS memory layer under the owid/etl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def owid_etl_memory_search(query: str, namespace: str = "owid_etl", k: int = 3) -> list:
    """Search OKTIMAS memory for owid/etl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def owid_etl_get_info() -> dict:
    """Return owid/etl integration info for discovery/registry."""
    return {
        "name": "owid/etl",
        "repo": "https://github.com/owid/etl",
        "license": "unverified",
        "kind": "adapter",
        "available": _OWID_ETL_AVAILABLE,
        "load_error": _OWID_ETL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_owid_etl_available",
            "owid_etl_memory_add",
            "owid_etl_memory_search",
        ],
    }


__all__ = [
    "is_owid_etl_available",
    "owid_etl_memory_add",
    "owid_etl_memory_search",
    "owid_etl_get_info",
]

if _OWID_ETL_AVAILABLE:
    _logger.info("owid/etl adapter configured")
else:
    _logger.debug("owid/etl adapter not configured")
