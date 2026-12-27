"""Frappe CRM integration for OKTIMAS.

Frappe CRM; lead/deal REST operations.
https://github.com/frappe/crm

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRAPPE_CRM_URL',)
_FRAPPE_CRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRAPPE_CRM_ENDPOINT = _val
        break
_FRAPPE_CRM_AVAILABLE = bool(_FRAPPE_CRM_ENDPOINT)
_FRAPPE_CRM_IMPORT_ERROR = None if _FRAPPE_CRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Frappe CRM adapter"
)


_logger = logging.getLogger("oktimas.frappe_crm")


def is_frappe_crm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRAPPE_CRM_AVAILABLE


def frappe_crm_memory_add(text: str, namespace: str = "frappe_crm") -> str:
    """Store a note in the OKTIMAS memory layer under the Frappe CRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def frappe_crm_memory_search(query: str, namespace: str = "frappe_crm", k: int = 3) -> list:
    """Search OKTIMAS memory for Frappe CRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def frappe_crm_get_info() -> dict:
    """Return Frappe CRM integration info for discovery/registry."""
    return {
        "name": "Frappe CRM",
        "repo": "https://github.com/frappe/crm",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _FRAPPE_CRM_AVAILABLE,
        "load_error": _FRAPPE_CRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_frappe_crm_available",
            "frappe_crm_memory_add",
            "frappe_crm_memory_search",
        ],
    }


__all__ = [
    "is_frappe_crm_available",
    "frappe_crm_memory_add",
    "frappe_crm_memory_search",
    "frappe_crm_get_info",
]

if _FRAPPE_CRM_AVAILABLE:
    _logger.info("Frappe CRM adapter configured")
else:
    _logger.debug("Frappe CRM adapter not configured")
