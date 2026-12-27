"""Mautic integration for OKTIMAS.

Marketing automation REST API.
https://github.com/mautic/mautic

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAUTIC_BASE_URL',)
_MAUTIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAUTIC_ENDPOINT = _val
        break
_MAUTIC_AVAILABLE = bool(_MAUTIC_ENDPOINT)
_MAUTIC_IMPORT_ERROR = None if _MAUTIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mautic adapter"
)


_logger = logging.getLogger("oktimas.mautic")


def is_mautic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAUTIC_AVAILABLE


def mautic_memory_add(text: str, namespace: str = "mautic") -> str:
    """Store a note in the OKTIMAS memory layer under the Mautic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mautic_memory_search(query: str, namespace: str = "mautic", k: int = 3) -> list:
    """Search OKTIMAS memory for Mautic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mautic_get_info() -> dict:
    """Return Mautic integration info for discovery/registry."""
    return {
        "name": "Mautic",
        "repo": "https://github.com/mautic/mautic",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _MAUTIC_AVAILABLE,
        "load_error": _MAUTIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mautic_available",
            "mautic_memory_add",
            "mautic_memory_search",
        ],
    }


__all__ = [
    "is_mautic_available",
    "mautic_memory_add",
    "mautic_memory_search",
    "mautic_get_info",
]

if _MAUTIC_AVAILABLE:
    _logger.info("Mautic adapter configured")
else:
    _logger.debug("Mautic adapter not configured")
