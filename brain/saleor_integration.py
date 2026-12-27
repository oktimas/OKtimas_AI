"""Saleor integration for OKTIMAS.

Headless GraphQL commerce platform; catalog/order API operations.
https://github.com/saleor/saleor

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SALEOR_API_URL',)
_SALEOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SALEOR_ENDPOINT = _val
        break
_SALEOR_AVAILABLE = bool(_SALEOR_ENDPOINT)
_SALEOR_IMPORT_ERROR = None if _SALEOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Saleor adapter"
)


_logger = logging.getLogger("oktimas.saleor")


def is_saleor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SALEOR_AVAILABLE


def saleor_memory_add(text: str, namespace: str = "saleor") -> str:
    """Store a note in the OKTIMAS memory layer under the Saleor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def saleor_memory_search(query: str, namespace: str = "saleor", k: int = 3) -> list:
    """Search OKTIMAS memory for Saleor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def saleor_get_info() -> dict:
    """Return Saleor integration info for discovery/registry."""
    return {
        "name": "Saleor",
        "repo": "https://github.com/saleor/saleor",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _SALEOR_AVAILABLE,
        "load_error": _SALEOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_saleor_available",
            "saleor_memory_add",
            "saleor_memory_search",
        ],
    }


__all__ = [
    "is_saleor_available",
    "saleor_memory_add",
    "saleor_memory_search",
    "saleor_get_info",
]

if _SALEOR_AVAILABLE:
    _logger.info("Saleor adapter configured")
else:
    _logger.debug("Saleor adapter not configured")
