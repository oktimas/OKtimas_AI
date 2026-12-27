"""InvoiceShelf integration for OKTIMAS.

Provides InvoiceShelf capabilities integrated into the OKTIMAS framework.
Invoice management

License: AGPL-3.0 (integrated as optional dependency)
Original: https://github.com/InvoiceShelf/InvoiceShelf
"""

from __future__ import annotations

import logging
import os

# InvoiceShelf integration - only load if available
_INVOICESHELF_AVAILABLE = False
_INVOICESHELF_IMPORT_ERROR = None
# No installable Python package; availability driven by env vars / CLI
_INVOICESHELF_AVAILABLE = False
_INVOICESHELF_IMPORT_ERROR = None

_logger = logging.getLogger("oktimas.invoiceshelf")


def is_invoiceshelf_available() -> bool:
    """Check if InvoiceShelf is available in the current environment."""
    return _INVOICESHELF_AVAILABLE


def invoiceshelf_memory_add(text: str, namespace: str = "invoiceshelf") -> str:
    """Add memory using InvoiceShelf namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def invoiceshelf_memory_search(query: str, namespace: str = "invoiceshelf", k: int = 3) -> list:
    """Search memory using InvoiceShelf query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def invoiceshelf_get_info() -> dict:
    """Return InvoiceShelf integration info for discovery/registry."""
    info = {
        "name": "InvoiceShelf",
        "repo": "https://github.com/InvoiceShelf/InvoiceShelf",
        "license": "AGPL-3.0",
        "available": _INVOICESHELF_AVAILABLE,
        "load_error": _INVOICESHELF_IMPORT_ERROR,
        "capabilities": [
            "is_invoiceshelf_available",
            "invoiceshelf_memory_add",
            "invoiceshelf_memory_search",
        ],
    }
    info["env_required"] = ['INVOICESHELF_URL', 'INVOICESHELF_TOKEN']
    info["env_present"] = {k: bool(os.getenv(k)) for k in ['INVOICESHELF_URL', 'INVOICESHELF_TOKEN']}
    return info


__all__ = [
    "is_invoiceshelf_available",
    "invoiceshelf_memory_add",
    "invoiceshelf_memory_search",
    "invoiceshelf_get_info",
]

if _INVOICESHELF_AVAILABLE:
    _logger.info("InvoiceShelf integration loaded successfully")
else:
    _logger.debug("InvoiceShelf not available - integration will be no-op")
