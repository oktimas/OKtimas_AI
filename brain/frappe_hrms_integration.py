"""Frappe HRMS integration for OKTIMAS.

HR and payroll API.
https://github.com/frappe/hrms

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRAPPE_HRMS_URL',)
_FRAPPE_HRMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRAPPE_HRMS_ENDPOINT = _val
        break
_FRAPPE_HRMS_AVAILABLE = bool(_FRAPPE_HRMS_ENDPOINT)
_FRAPPE_HRMS_IMPORT_ERROR = None if _FRAPPE_HRMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Frappe HRMS adapter"
)


_logger = logging.getLogger("oktimas.frappe_hrms")


def is_frappe_hrms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRAPPE_HRMS_AVAILABLE


def frappe_hrms_memory_add(text: str, namespace: str = "frappe_hrms") -> str:
    """Store a note in the OKTIMAS memory layer under the Frappe HRMS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def frappe_hrms_memory_search(query: str, namespace: str = "frappe_hrms", k: int = 3) -> list:
    """Search OKTIMAS memory for Frappe HRMS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def frappe_hrms_get_info() -> dict:
    """Return Frappe HRMS integration info for discovery/registry."""
    return {
        "name": "Frappe HRMS",
        "repo": "https://github.com/frappe/hrms",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _FRAPPE_HRMS_AVAILABLE,
        "load_error": _FRAPPE_HRMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_frappe_hrms_available",
            "frappe_hrms_memory_add",
            "frappe_hrms_memory_search",
        ],
    }


__all__ = [
    "is_frappe_hrms_available",
    "frappe_hrms_memory_add",
    "frappe_hrms_memory_search",
    "frappe_hrms_get_info",
]

if _FRAPPE_HRMS_AVAILABLE:
    _logger.info("Frappe HRMS adapter configured")
else:
    _logger.debug("Frappe HRMS adapter not configured")
