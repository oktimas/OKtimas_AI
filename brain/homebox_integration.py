"""Homebox integration for OKTIMAS.

Homebox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sysadminsmedia/homebox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOMEBOX_URL',)
_HOMEBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOMEBOX_ENDPOINT = _val
        break
_HOMEBOX_AVAILABLE = bool(_HOMEBOX_ENDPOINT)
_HOMEBOX_IMPORT_ERROR = None if _HOMEBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Homebox adapter"
)


_logger = logging.getLogger("oktimas.homebox")


def is_homebox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOMEBOX_AVAILABLE


def homebox_memory_add(text: str, namespace: str = "homebox") -> str:
    """Store a note in the OKTIMAS memory layer under the Homebox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def homebox_memory_search(query: str, namespace: str = "homebox", k: int = 3) -> list:
    """Search OKTIMAS memory for Homebox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def homebox_get_info() -> dict:
    """Return Homebox integration info for discovery/registry."""
    return {
        "name": "Homebox",
        "repo": "https://github.com/sysadminsmedia/homebox",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOMEBOX_AVAILABLE,
        "load_error": _HOMEBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_homebox_available",
            "homebox_memory_add",
            "homebox_memory_search",
        ],
    }


__all__ = [
    "is_homebox_available",
    "homebox_memory_add",
    "homebox_memory_search",
    "homebox_get_info",
]

if _HOMEBOX_AVAILABLE:
    _logger.info("Homebox adapter configured")
else:
    _logger.debug("Homebox adapter not configured")
