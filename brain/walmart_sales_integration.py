"""Walmart Sales integration for OKTIMAS.

Walmart Sales (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mohammedshehbazdamkar/walmart-sales-data-analysis--sql-project

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WALMART_SALES_URL',)
_WALMART_SALES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WALMART_SALES_ENDPOINT = _val
        break
_WALMART_SALES_AVAILABLE = bool(_WALMART_SALES_ENDPOINT)
_WALMART_SALES_IMPORT_ERROR = None if _WALMART_SALES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Walmart Sales adapter"
)


_logger = logging.getLogger("oktimas.walmart_sales")


def is_walmart_sales_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WALMART_SALES_AVAILABLE


def walmart_sales_memory_add(text: str, namespace: str = "walmart_sales") -> str:
    """Store a note in the OKTIMAS memory layer under the Walmart Sales namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def walmart_sales_memory_search(query: str, namespace: str = "walmart_sales", k: int = 3) -> list:
    """Search OKTIMAS memory for Walmart Sales notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def walmart_sales_get_info() -> dict:
    """Return Walmart Sales integration info for discovery/registry."""
    return {
        "name": "Walmart Sales",
        "repo": "https://github.com/mohammedshehbazdamkar/walmart-sales-data-analysis--sql-project",
        "license": "unverified",
        "kind": "adapter",
        "available": _WALMART_SALES_AVAILABLE,
        "load_error": _WALMART_SALES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_walmart_sales_available",
            "walmart_sales_memory_add",
            "walmart_sales_memory_search",
        ],
    }


__all__ = [
    "is_walmart_sales_available",
    "walmart_sales_memory_add",
    "walmart_sales_memory_search",
    "walmart_sales_get_info",
]

if _WALMART_SALES_AVAILABLE:
    _logger.info("Walmart Sales adapter configured")
else:
    _logger.debug("Walmart Sales adapter not configured")
