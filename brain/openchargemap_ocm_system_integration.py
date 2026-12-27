"""openchargemap/ocm-system integration for OKTIMAS.

openchargemap/ocm-system (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openchargemap/ocm-system

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCHARGEMAP_OCM_SYSTEM_URL',)
_OPENCHARGEMAP_OCM_SYSTEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCHARGEMAP_OCM_SYSTEM_ENDPOINT = _val
        break
_OPENCHARGEMAP_OCM_SYSTEM_AVAILABLE = bool(_OPENCHARGEMAP_OCM_SYSTEM_ENDPOINT)
_OPENCHARGEMAP_OCM_SYSTEM_IMPORT_ERROR = None if _OPENCHARGEMAP_OCM_SYSTEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openchargemap/ocm-system adapter"
)


_logger = logging.getLogger("oktimas.openchargemap_ocm_system")


def is_openchargemap_ocm_system_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCHARGEMAP_OCM_SYSTEM_AVAILABLE


def openchargemap_ocm_system_memory_add(text: str, namespace: str = "openchargemap_ocm_system") -> str:
    """Store a note in the OKTIMAS memory layer under the openchargemap/ocm-system namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openchargemap_ocm_system_memory_search(query: str, namespace: str = "openchargemap_ocm_system", k: int = 3) -> list:
    """Search OKTIMAS memory for openchargemap/ocm-system notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openchargemap_ocm_system_get_info() -> dict:
    """Return openchargemap/ocm-system integration info for discovery/registry."""
    return {
        "name": "openchargemap/ocm-system",
        "repo": "https://github.com/openchargemap/ocm-system",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCHARGEMAP_OCM_SYSTEM_AVAILABLE,
        "load_error": _OPENCHARGEMAP_OCM_SYSTEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openchargemap_ocm_system_available",
            "openchargemap_ocm_system_memory_add",
            "openchargemap_ocm_system_memory_search",
        ],
    }


__all__ = [
    "is_openchargemap_ocm_system_available",
    "openchargemap_ocm_system_memory_add",
    "openchargemap_ocm_system_memory_search",
    "openchargemap_ocm_system_get_info",
]

if _OPENCHARGEMAP_OCM_SYSTEM_AVAILABLE:
    _logger.info("openchargemap/ocm-system adapter configured")
else:
    _logger.debug("openchargemap/ocm-system adapter not configured")
