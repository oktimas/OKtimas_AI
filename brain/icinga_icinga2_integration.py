"""Icinga/icinga2 integration for OKTIMAS.

Icinga/icinga2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Icinga/icinga2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ICINGA_ICINGA2_URL',)
_ICINGA_ICINGA2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ICINGA_ICINGA2_ENDPOINT = _val
        break
_ICINGA_ICINGA2_AVAILABLE = bool(_ICINGA_ICINGA2_ENDPOINT)
_ICINGA_ICINGA2_IMPORT_ERROR = None if _ICINGA_ICINGA2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Icinga/icinga2 adapter"
)


_logger = logging.getLogger("oktimas.icinga_icinga2")


def is_icinga_icinga2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ICINGA_ICINGA2_AVAILABLE


def icinga_icinga2_memory_add(text: str, namespace: str = "icinga_icinga2") -> str:
    """Store a note in the OKTIMAS memory layer under the Icinga/icinga2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def icinga_icinga2_memory_search(query: str, namespace: str = "icinga_icinga2", k: int = 3) -> list:
    """Search OKTIMAS memory for Icinga/icinga2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def icinga_icinga2_get_info() -> dict:
    """Return Icinga/icinga2 integration info for discovery/registry."""
    return {
        "name": "Icinga/icinga2",
        "repo": "https://github.com/Icinga/icinga2",
        "license": "unverified",
        "kind": "adapter",
        "available": _ICINGA_ICINGA2_AVAILABLE,
        "load_error": _ICINGA_ICINGA2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_icinga_icinga2_available",
            "icinga_icinga2_memory_add",
            "icinga_icinga2_memory_search",
        ],
    }


__all__ = [
    "is_icinga_icinga2_available",
    "icinga_icinga2_memory_add",
    "icinga_icinga2_memory_search",
    "icinga_icinga2_get_info",
]

if _ICINGA_ICINGA2_AVAILABLE:
    _logger.info("Icinga/icinga2 adapter configured")
else:
    _logger.debug("Icinga/icinga2 adapter not configured")
