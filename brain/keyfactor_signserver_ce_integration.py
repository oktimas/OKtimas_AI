"""Keyfactor/signserver-ce integration for OKTIMAS.

Keyfactor/signserver-ce (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Keyfactor/signserver-ce

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KEYFACTOR_SIGNSERVER_CE_URL',)
_KEYFACTOR_SIGNSERVER_CE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KEYFACTOR_SIGNSERVER_CE_ENDPOINT = _val
        break
_KEYFACTOR_SIGNSERVER_CE_AVAILABLE = bool(_KEYFACTOR_SIGNSERVER_CE_ENDPOINT)
_KEYFACTOR_SIGNSERVER_CE_IMPORT_ERROR = None if _KEYFACTOR_SIGNSERVER_CE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Keyfactor/signserver-ce adapter"
)


_logger = logging.getLogger("oktimas.keyfactor_signserver_ce")


def is_keyfactor_signserver_ce_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KEYFACTOR_SIGNSERVER_CE_AVAILABLE


def keyfactor_signserver_ce_memory_add(text: str, namespace: str = "keyfactor_signserver_ce") -> str:
    """Store a note in the OKTIMAS memory layer under the Keyfactor/signserver-ce namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def keyfactor_signserver_ce_memory_search(query: str, namespace: str = "keyfactor_signserver_ce", k: int = 3) -> list:
    """Search OKTIMAS memory for Keyfactor/signserver-ce notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def keyfactor_signserver_ce_get_info() -> dict:
    """Return Keyfactor/signserver-ce integration info for discovery/registry."""
    return {
        "name": "Keyfactor/signserver-ce",
        "repo": "https://github.com/Keyfactor/signserver-ce",
        "license": "unverified",
        "kind": "adapter",
        "available": _KEYFACTOR_SIGNSERVER_CE_AVAILABLE,
        "load_error": _KEYFACTOR_SIGNSERVER_CE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_keyfactor_signserver_ce_available",
            "keyfactor_signserver_ce_memory_add",
            "keyfactor_signserver_ce_memory_search",
        ],
    }


__all__ = [
    "is_keyfactor_signserver_ce_available",
    "keyfactor_signserver_ce_memory_add",
    "keyfactor_signserver_ce_memory_search",
    "keyfactor_signserver_ce_get_info",
]

if _KEYFACTOR_SIGNSERVER_CE_AVAILABLE:
    _logger.info("Keyfactor/signserver-ce adapter configured")
else:
    _logger.debug("Keyfactor/signserver-ce adapter not configured")
