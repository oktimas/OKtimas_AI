"""Icinga/icingaweb2 integration for OKTIMAS.

Icinga/icingaweb2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Icinga/icingaweb2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ICINGA_ICINGAWEB2_URL',)
_ICINGA_ICINGAWEB2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ICINGA_ICINGAWEB2_ENDPOINT = _val
        break
_ICINGA_ICINGAWEB2_AVAILABLE = bool(_ICINGA_ICINGAWEB2_ENDPOINT)
_ICINGA_ICINGAWEB2_IMPORT_ERROR = None if _ICINGA_ICINGAWEB2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Icinga/icingaweb2 adapter"
)


_logger = logging.getLogger("oktimas.icinga_icingaweb2")


def is_icinga_icingaweb2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ICINGA_ICINGAWEB2_AVAILABLE


def icinga_icingaweb2_memory_add(text: str, namespace: str = "icinga_icingaweb2") -> str:
    """Store a note in the OKTIMAS memory layer under the Icinga/icingaweb2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def icinga_icingaweb2_memory_search(query: str, namespace: str = "icinga_icingaweb2", k: int = 3) -> list:
    """Search OKTIMAS memory for Icinga/icingaweb2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def icinga_icingaweb2_get_info() -> dict:
    """Return Icinga/icingaweb2 integration info for discovery/registry."""
    return {
        "name": "Icinga/icingaweb2",
        "repo": "https://github.com/Icinga/icingaweb2",
        "license": "unverified",
        "kind": "adapter",
        "available": _ICINGA_ICINGAWEB2_AVAILABLE,
        "load_error": _ICINGA_ICINGAWEB2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_icinga_icingaweb2_available",
            "icinga_icingaweb2_memory_add",
            "icinga_icingaweb2_memory_search",
        ],
    }


__all__ = [
    "is_icinga_icingaweb2_available",
    "icinga_icingaweb2_memory_add",
    "icinga_icingaweb2_memory_search",
    "icinga_icingaweb2_get_info",
]

if _ICINGA_ICINGAWEB2_AVAILABLE:
    _logger.info("Icinga/icingaweb2 adapter configured")
else:
    _logger.debug("Icinga/icingaweb2 adapter not configured")
