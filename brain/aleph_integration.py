"""Aleph integration for OKTIMAS.

Aleph (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alephdata/aleph

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALEPH_URL',)
_ALEPH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALEPH_ENDPOINT = _val
        break
_ALEPH_AVAILABLE = bool(_ALEPH_ENDPOINT)
_ALEPH_IMPORT_ERROR = None if _ALEPH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Aleph adapter"
)


_logger = logging.getLogger("oktimas.aleph")


def is_aleph_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALEPH_AVAILABLE


def aleph_memory_add(text: str, namespace: str = "aleph") -> str:
    """Store a note in the OKTIMAS memory layer under the Aleph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aleph_memory_search(query: str, namespace: str = "aleph", k: int = 3) -> list:
    """Search OKTIMAS memory for Aleph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aleph_get_info() -> dict:
    """Return Aleph integration info for discovery/registry."""
    return {
        "name": "Aleph",
        "repo": "https://github.com/alephdata/aleph",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALEPH_AVAILABLE,
        "load_error": _ALEPH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aleph_available",
            "aleph_memory_add",
            "aleph_memory_search",
        ],
    }


__all__ = [
    "is_aleph_available",
    "aleph_memory_add",
    "aleph_memory_search",
    "aleph_get_info",
]

if _ALEPH_AVAILABLE:
    _logger.info("Aleph adapter configured")
else:
    _logger.debug("Aleph adapter not configured")
