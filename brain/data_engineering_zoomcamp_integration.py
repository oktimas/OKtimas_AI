"""data-engineering-zoomcamp integration for OKTIMAS.

data-engineering-zoomcamp (unverified) [1382] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DataTalksClub/data-engineering-zoomcamp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DATA_ENGINEERING_ZOOMCAMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATA_ENGINEERING_ZOOMCAMP_ENDPOINT = _val
        break
_DATA_ENGINEERING_ZOOMCAMP_AVAILABLE = bool(_DATA_ENGINEERING_ZOOMCAMP_ENDPOINT)
_DATA_ENGINEERING_ZOOMCAMP_IMPORT_ERROR = None if _DATA_ENGINEERING_ZOOMCAMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the data-engineering-zoomcamp adapter"
)


_logger = logging.getLogger("oktimas.data_engineering_zoomcamp")


def is_data_engineering_zoomcamp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATA_ENGINEERING_ZOOMCAMP_AVAILABLE


def data_engineering_zoomcamp_memory_add(text: str, namespace: str = "data_engineering_zoomcamp") -> str:
    """Store a note in the OKTIMAS memory layer under the data-engineering-zoomcamp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def data_engineering_zoomcamp_memory_search(query: str, namespace: str = "data_engineering_zoomcamp", k: int = 3) -> list:
    """Search OKTIMAS memory for data-engineering-zoomcamp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def data_engineering_zoomcamp_get_info() -> dict:
    """Return data-engineering-zoomcamp integration info for discovery/registry."""
    return {
        "name": "data-engineering-zoomcamp",
        "repo": "https://github.com/DataTalksClub/data-engineering-zoomcamp",
        "license": "unverified",
        "kind": "adapter",
        "available": _DATA_ENGINEERING_ZOOMCAMP_AVAILABLE,
        "load_error": _DATA_ENGINEERING_ZOOMCAMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_data_engineering_zoomcamp_available",
            "data_engineering_zoomcamp_memory_add",
            "data_engineering_zoomcamp_memory_search",
        ],
    }


__all__ = [
    "is_data_engineering_zoomcamp_available",
    "data_engineering_zoomcamp_memory_add",
    "data_engineering_zoomcamp_memory_search",
    "data_engineering_zoomcamp_get_info",
]

if _DATA_ENGINEERING_ZOOMCAMP_AVAILABLE:
    _logger.info("data-engineering-zoomcamp adapter configured")
else:
    _logger.debug("data-engineering-zoomcamp adapter not configured")
