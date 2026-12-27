"""Atomic CRM integration for OKTIMAS.

Atomic CRM (unverified) [684] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/marmelab/atomic-crm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ATOMIC_CRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATOMIC_CRM_ENDPOINT = _val
        break
_ATOMIC_CRM_AVAILABLE = bool(_ATOMIC_CRM_ENDPOINT)
_ATOMIC_CRM_IMPORT_ERROR = None if _ATOMIC_CRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Atomic CRM adapter"
)


_logger = logging.getLogger("oktimas.atomic_crm")


def is_atomic_crm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATOMIC_CRM_AVAILABLE


def atomic_crm_memory_add(text: str, namespace: str = "atomic_crm") -> str:
    """Store a note in the OKTIMAS memory layer under the Atomic CRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atomic_crm_memory_search(query: str, namespace: str = "atomic_crm", k: int = 3) -> list:
    """Search OKTIMAS memory for Atomic CRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atomic_crm_get_info() -> dict:
    """Return Atomic CRM integration info for discovery/registry."""
    return {
        "name": "Atomic CRM",
        "repo": "https://github.com/marmelab/atomic-crm",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATOMIC_CRM_AVAILABLE,
        "load_error": _ATOMIC_CRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_atomic_crm_available",
            "atomic_crm_memory_add",
            "atomic_crm_memory_search",
        ],
    }


__all__ = [
    "is_atomic_crm_available",
    "atomic_crm_memory_add",
    "atomic_crm_memory_search",
    "atomic_crm_get_info",
]

if _ATOMIC_CRM_AVAILABLE:
    _logger.info("Atomic CRM adapter configured")
else:
    _logger.debug("Atomic CRM adapter not configured")
