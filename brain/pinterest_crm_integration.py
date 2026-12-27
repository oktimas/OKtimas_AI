"""Pinterest CRM integration for OKTIMAS.

Pinterest CRM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pinterest/pinterest-crm-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PINTEREST_CRM_URL',)
_PINTEREST_CRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PINTEREST_CRM_ENDPOINT = _val
        break
_PINTEREST_CRM_AVAILABLE = bool(_PINTEREST_CRM_ENDPOINT)
_PINTEREST_CRM_IMPORT_ERROR = None if _PINTEREST_CRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pinterest CRM adapter"
)


_logger = logging.getLogger("oktimas.pinterest_crm")


def is_pinterest_crm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PINTEREST_CRM_AVAILABLE


def pinterest_crm_memory_add(text: str, namespace: str = "pinterest_crm") -> str:
    """Store a note in the OKTIMAS memory layer under the Pinterest CRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pinterest_crm_memory_search(query: str, namespace: str = "pinterest_crm", k: int = 3) -> list:
    """Search OKTIMAS memory for Pinterest CRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pinterest_crm_get_info() -> dict:
    """Return Pinterest CRM integration info for discovery/registry."""
    return {
        "name": "Pinterest CRM",
        "repo": "https://github.com/pinterest/pinterest-crm-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _PINTEREST_CRM_AVAILABLE,
        "load_error": _PINTEREST_CRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pinterest_crm_available",
            "pinterest_crm_memory_add",
            "pinterest_crm_memory_search",
        ],
    }


__all__ = [
    "is_pinterest_crm_available",
    "pinterest_crm_memory_add",
    "pinterest_crm_memory_search",
    "pinterest_crm_get_info",
]

if _PINTEREST_CRM_AVAILABLE:
    _logger.info("Pinterest CRM adapter configured")
else:
    _logger.debug("Pinterest CRM adapter not configured")
