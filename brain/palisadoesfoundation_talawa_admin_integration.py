"""PalisadoesFoundation/talawa-admin integration for OKTIMAS.

PalisadoesFoundation/talawa-admin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PalisadoesFoundation/talawa-admin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PALISADOESFOUNDATION_TALAWA_ADMIN_URL',)
_PALISADOESFOUNDATION_TALAWA_ADMIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PALISADOESFOUNDATION_TALAWA_ADMIN_ENDPOINT = _val
        break
_PALISADOESFOUNDATION_TALAWA_ADMIN_AVAILABLE = bool(_PALISADOESFOUNDATION_TALAWA_ADMIN_ENDPOINT)
_PALISADOESFOUNDATION_TALAWA_ADMIN_IMPORT_ERROR = None if _PALISADOESFOUNDATION_TALAWA_ADMIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PalisadoesFoundation/talawa-admin adapter"
)


_logger = logging.getLogger("oktimas.palisadoesfoundation_talawa_admin")


def is_palisadoesfoundation_talawa_admin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PALISADOESFOUNDATION_TALAWA_ADMIN_AVAILABLE


def palisadoesfoundation_talawa_admin_memory_add(text: str, namespace: str = "palisadoesfoundation_talawa_admin") -> str:
    """Store a note in the OKTIMAS memory layer under the PalisadoesFoundation/talawa-admin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def palisadoesfoundation_talawa_admin_memory_search(query: str, namespace: str = "palisadoesfoundation_talawa_admin", k: int = 3) -> list:
    """Search OKTIMAS memory for PalisadoesFoundation/talawa-admin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def palisadoesfoundation_talawa_admin_get_info() -> dict:
    """Return PalisadoesFoundation/talawa-admin integration info for discovery/registry."""
    return {
        "name": "PalisadoesFoundation/talawa-admin",
        "repo": "https://github.com/PalisadoesFoundation/talawa-admin",
        "license": "unverified",
        "kind": "adapter",
        "available": _PALISADOESFOUNDATION_TALAWA_ADMIN_AVAILABLE,
        "load_error": _PALISADOESFOUNDATION_TALAWA_ADMIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_palisadoesfoundation_talawa_admin_available",
            "palisadoesfoundation_talawa_admin_memory_add",
            "palisadoesfoundation_talawa_admin_memory_search",
        ],
    }


__all__ = [
    "is_palisadoesfoundation_talawa_admin_available",
    "palisadoesfoundation_talawa_admin_memory_add",
    "palisadoesfoundation_talawa_admin_memory_search",
    "palisadoesfoundation_talawa_admin_get_info",
]

if _PALISADOESFOUNDATION_TALAWA_ADMIN_AVAILABLE:
    _logger.info("PalisadoesFoundation/talawa-admin adapter configured")
else:
    _logger.debug("PalisadoesFoundation/talawa-admin adapter not configured")
