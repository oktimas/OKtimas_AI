"""Frappe Helpdesk integration for OKTIMAS.

Frappe Helpdesk (unverified) [1210] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/frappe/helpdesk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HELPDESK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HELPDESK_ENDPOINT = _val
        break
_HELPDESK_AVAILABLE = bool(_HELPDESK_ENDPOINT)
_HELPDESK_IMPORT_ERROR = None if _HELPDESK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Frappe Helpdesk adapter"
)


_logger = logging.getLogger("oktimas.helpdesk")


def is_helpdesk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HELPDESK_AVAILABLE


def helpdesk_memory_add(text: str, namespace: str = "helpdesk") -> str:
    """Store a note in the OKTIMAS memory layer under the Frappe Helpdesk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def helpdesk_memory_search(query: str, namespace: str = "helpdesk", k: int = 3) -> list:
    """Search OKTIMAS memory for Frappe Helpdesk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def helpdesk_get_info() -> dict:
    """Return Frappe Helpdesk integration info for discovery/registry."""
    return {
        "name": "Frappe Helpdesk",
        "repo": "https://github.com/frappe/helpdesk",
        "license": "unverified",
        "kind": "adapter",
        "available": _HELPDESK_AVAILABLE,
        "load_error": _HELPDESK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_helpdesk_available",
            "helpdesk_memory_add",
            "helpdesk_memory_search",
        ],
    }


__all__ = [
    "is_helpdesk_available",
    "helpdesk_memory_add",
    "helpdesk_memory_search",
    "helpdesk_get_info",
]

if _HELPDESK_AVAILABLE:
    _logger.info("Frappe Helpdesk adapter configured")
else:
    _logger.debug("Frappe Helpdesk adapter not configured")
