"""Packer integration for OKTIMAS.

Packer (unverified) [392] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashicorp/packer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PACKER_URL',)
_PACKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PACKER_ENDPOINT = _val
        break
_PACKER_AVAILABLE = bool(_PACKER_ENDPOINT)
_PACKER_IMPORT_ERROR = None if _PACKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Packer adapter"
)


_logger = logging.getLogger("oktimas.packer")


def is_packer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PACKER_AVAILABLE


def packer_memory_add(text: str, namespace: str = "packer") -> str:
    """Store a note in the OKTIMAS memory layer under the Packer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def packer_memory_search(query: str, namespace: str = "packer", k: int = 3) -> list:
    """Search OKTIMAS memory for Packer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def packer_get_info() -> dict:
    """Return Packer integration info for discovery/registry."""
    return {
        "name": "Packer",
        "repo": "https://github.com/hashicorp/packer",
        "license": "unverified",
        "kind": "adapter",
        "available": _PACKER_AVAILABLE,
        "load_error": _PACKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_packer_available",
            "packer_memory_add",
            "packer_memory_search",
        ],
    }


__all__ = [
    "is_packer_available",
    "packer_memory_add",
    "packer_memory_search",
    "packer_get_info",
]

if _PACKER_AVAILABLE:
    _logger.info("Packer adapter configured")
else:
    _logger.debug("Packer adapter not configured")
