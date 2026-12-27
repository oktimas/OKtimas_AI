"""Amazon Sales integration for OKTIMAS.

Amazon Sales (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/govinda25072003-ai/pbi-amazon-sales-dash

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMAZON_SALES_URL',)
_AMAZON_SALES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMAZON_SALES_ENDPOINT = _val
        break
_AMAZON_SALES_AVAILABLE = bool(_AMAZON_SALES_ENDPOINT)
_AMAZON_SALES_IMPORT_ERROR = None if _AMAZON_SALES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Amazon Sales adapter"
)


_logger = logging.getLogger("oktimas.amazon_sales")


def is_amazon_sales_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMAZON_SALES_AVAILABLE


def amazon_sales_memory_add(text: str, namespace: str = "amazon_sales") -> str:
    """Store a note in the OKTIMAS memory layer under the Amazon Sales namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amazon_sales_memory_search(query: str, namespace: str = "amazon_sales", k: int = 3) -> list:
    """Search OKTIMAS memory for Amazon Sales notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amazon_sales_get_info() -> dict:
    """Return Amazon Sales integration info for discovery/registry."""
    return {
        "name": "Amazon Sales",
        "repo": "https://github.com/govinda25072003-ai/pbi-amazon-sales-dash",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMAZON_SALES_AVAILABLE,
        "load_error": _AMAZON_SALES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amazon_sales_available",
            "amazon_sales_memory_add",
            "amazon_sales_memory_search",
        ],
    }


__all__ = [
    "is_amazon_sales_available",
    "amazon_sales_memory_add",
    "amazon_sales_memory_search",
    "amazon_sales_get_info",
]

if _AMAZON_SALES_AVAILABLE:
    _logger.info("Amazon Sales adapter configured")
else:
    _logger.debug("Amazon Sales adapter not configured")
