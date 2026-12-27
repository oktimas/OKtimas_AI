"""DSpace/RestContract integration for OKTIMAS.

DSpace/RestContract (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DSpace/RestContract

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSPACE_RESTCONTRACT_URL',)
_DSPACE_RESTCONTRACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSPACE_RESTCONTRACT_ENDPOINT = _val
        break
_DSPACE_RESTCONTRACT_AVAILABLE = bool(_DSPACE_RESTCONTRACT_ENDPOINT)
_DSPACE_RESTCONTRACT_IMPORT_ERROR = None if _DSPACE_RESTCONTRACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DSpace/RestContract adapter"
)


_logger = logging.getLogger("oktimas.dspace_restcontract")


def is_dspace_restcontract_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSPACE_RESTCONTRACT_AVAILABLE


def dspace_restcontract_memory_add(text: str, namespace: str = "dspace_restcontract") -> str:
    """Store a note in the OKTIMAS memory layer under the DSpace/RestContract namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dspace_restcontract_memory_search(query: str, namespace: str = "dspace_restcontract", k: int = 3) -> list:
    """Search OKTIMAS memory for DSpace/RestContract notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dspace_restcontract_get_info() -> dict:
    """Return DSpace/RestContract integration info for discovery/registry."""
    return {
        "name": "DSpace/RestContract",
        "repo": "https://github.com/DSpace/RestContract",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSPACE_RESTCONTRACT_AVAILABLE,
        "load_error": _DSPACE_RESTCONTRACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dspace_restcontract_available",
            "dspace_restcontract_memory_add",
            "dspace_restcontract_memory_search",
        ],
    }


__all__ = [
    "is_dspace_restcontract_available",
    "dspace_restcontract_memory_add",
    "dspace_restcontract_memory_search",
    "dspace_restcontract_get_info",
]

if _DSPACE_RESTCONTRACT_AVAILABLE:
    _logger.info("DSpace/RestContract adapter configured")
else:
    _logger.debug("DSpace/RestContract adapter not configured")
