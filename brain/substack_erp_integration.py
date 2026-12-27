"""Substack ERP integration for OKTIMAS.

Substack ERP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/substack/substack-erp-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUBSTACK_ERP_URL',)
_SUBSTACK_ERP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUBSTACK_ERP_ENDPOINT = _val
        break
_SUBSTACK_ERP_AVAILABLE = bool(_SUBSTACK_ERP_ENDPOINT)
_SUBSTACK_ERP_IMPORT_ERROR = None if _SUBSTACK_ERP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Substack ERP adapter"
)


_logger = logging.getLogger("oktimas.substack_erp")


def is_substack_erp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUBSTACK_ERP_AVAILABLE


def substack_erp_memory_add(text: str, namespace: str = "substack_erp") -> str:
    """Store a note in the OKTIMAS memory layer under the Substack ERP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def substack_erp_memory_search(query: str, namespace: str = "substack_erp", k: int = 3) -> list:
    """Search OKTIMAS memory for Substack ERP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def substack_erp_get_info() -> dict:
    """Return Substack ERP integration info for discovery/registry."""
    return {
        "name": "Substack ERP",
        "repo": "https://github.com/substack/substack-erp-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUBSTACK_ERP_AVAILABLE,
        "load_error": _SUBSTACK_ERP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_substack_erp_available",
            "substack_erp_memory_add",
            "substack_erp_memory_search",
        ],
    }


__all__ = [
    "is_substack_erp_available",
    "substack_erp_memory_add",
    "substack_erp_memory_search",
    "substack_erp_get_info",
]

if _SUBSTACK_ERP_AVAILABLE:
    _logger.info("Substack ERP adapter configured")
else:
    _logger.debug("Substack ERP adapter not configured")
