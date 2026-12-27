"""Automattic/simplenote-electron integration for OKTIMAS.

Automattic/simplenote-electron (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Automattic/simplenote-electron

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOMATTIC_SIMPLENOTE_ELECTRON_URL',)
_AUTOMATTIC_SIMPLENOTE_ELECTRON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOMATTIC_SIMPLENOTE_ELECTRON_ENDPOINT = _val
        break
_AUTOMATTIC_SIMPLENOTE_ELECTRON_AVAILABLE = bool(_AUTOMATTIC_SIMPLENOTE_ELECTRON_ENDPOINT)
_AUTOMATTIC_SIMPLENOTE_ELECTRON_IMPORT_ERROR = None if _AUTOMATTIC_SIMPLENOTE_ELECTRON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Automattic/simplenote-electron adapter"
)


_logger = logging.getLogger("oktimas.automattic_simplenote_electron")


def is_automattic_simplenote_electron_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOMATTIC_SIMPLENOTE_ELECTRON_AVAILABLE


def automattic_simplenote_electron_memory_add(text: str, namespace: str = "automattic_simplenote_electron") -> str:
    """Store a note in the OKTIMAS memory layer under the Automattic/simplenote-electron namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def automattic_simplenote_electron_memory_search(query: str, namespace: str = "automattic_simplenote_electron", k: int = 3) -> list:
    """Search OKTIMAS memory for Automattic/simplenote-electron notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def automattic_simplenote_electron_get_info() -> dict:
    """Return Automattic/simplenote-electron integration info for discovery/registry."""
    return {
        "name": "Automattic/simplenote-electron",
        "repo": "https://github.com/Automattic/simplenote-electron",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOMATTIC_SIMPLENOTE_ELECTRON_AVAILABLE,
        "load_error": _AUTOMATTIC_SIMPLENOTE_ELECTRON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_automattic_simplenote_electron_available",
            "automattic_simplenote_electron_memory_add",
            "automattic_simplenote_electron_memory_search",
        ],
    }


__all__ = [
    "is_automattic_simplenote_electron_available",
    "automattic_simplenote_electron_memory_add",
    "automattic_simplenote_electron_memory_search",
    "automattic_simplenote_electron_get_info",
]

if _AUTOMATTIC_SIMPLENOTE_ELECTRON_AVAILABLE:
    _logger.info("Automattic/simplenote-electron adapter configured")
else:
    _logger.debug("Automattic/simplenote-electron adapter not configured")
