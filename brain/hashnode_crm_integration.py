"""Hashnode CRM integration for OKTIMAS.

Hashnode CRM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashnode/hashnode-crm-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HASHNODE_CRM_URL',)
_HASHNODE_CRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HASHNODE_CRM_ENDPOINT = _val
        break
_HASHNODE_CRM_AVAILABLE = bool(_HASHNODE_CRM_ENDPOINT)
_HASHNODE_CRM_IMPORT_ERROR = None if _HASHNODE_CRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hashnode CRM adapter"
)


_logger = logging.getLogger("oktimas.hashnode_crm")


def is_hashnode_crm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HASHNODE_CRM_AVAILABLE


def hashnode_crm_memory_add(text: str, namespace: str = "hashnode_crm") -> str:
    """Store a note in the OKTIMAS memory layer under the Hashnode CRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hashnode_crm_memory_search(query: str, namespace: str = "hashnode_crm", k: int = 3) -> list:
    """Search OKTIMAS memory for Hashnode CRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hashnode_crm_get_info() -> dict:
    """Return Hashnode CRM integration info for discovery/registry."""
    return {
        "name": "Hashnode CRM",
        "repo": "https://github.com/hashnode/hashnode-crm-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _HASHNODE_CRM_AVAILABLE,
        "load_error": _HASHNODE_CRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hashnode_crm_available",
            "hashnode_crm_memory_add",
            "hashnode_crm_memory_search",
        ],
    }


__all__ = [
    "is_hashnode_crm_available",
    "hashnode_crm_memory_add",
    "hashnode_crm_memory_search",
    "hashnode_crm_get_info",
]

if _HASHNODE_CRM_AVAILABLE:
    _logger.info("Hashnode CRM adapter configured")
else:
    _logger.debug("Hashnode CRM adapter not configured")
