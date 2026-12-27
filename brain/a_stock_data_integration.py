"""a-stock-data integration for OKTIMAS.

a-stock-data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simonlin1212/a-stock-data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('A_STOCK_DATA_URL',)
_A_STOCK_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _A_STOCK_DATA_ENDPOINT = _val
        break
_A_STOCK_DATA_AVAILABLE = bool(_A_STOCK_DATA_ENDPOINT)
_A_STOCK_DATA_IMPORT_ERROR = None if _A_STOCK_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the a-stock-data adapter"
)


_logger = logging.getLogger("oktimas.a_stock_data")


def is_a_stock_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _A_STOCK_DATA_AVAILABLE


def a_stock_data_memory_add(text: str, namespace: str = "a_stock_data") -> str:
    """Store a note in the OKTIMAS memory layer under the a-stock-data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def a_stock_data_memory_search(query: str, namespace: str = "a_stock_data", k: int = 3) -> list:
    """Search OKTIMAS memory for a-stock-data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def a_stock_data_get_info() -> dict:
    """Return a-stock-data integration info for discovery/registry."""
    return {
        "name": "a-stock-data",
        "repo": "https://github.com/simonlin1212/a-stock-data",
        "license": "unverified",
        "kind": "adapter",
        "available": _A_STOCK_DATA_AVAILABLE,
        "load_error": _A_STOCK_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_a_stock_data_available",
            "a_stock_data_memory_add",
            "a_stock_data_memory_search",
        ],
    }


__all__ = [
    "is_a_stock_data_available",
    "a_stock_data_memory_add",
    "a_stock_data_memory_search",
    "a_stock_data_get_info",
]

if _A_STOCK_DATA_AVAILABLE:
    _logger.info("a-stock-data adapter configured")
else:
    _logger.debug("a-stock-data adapter not configured")
