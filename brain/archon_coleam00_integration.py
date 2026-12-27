"""Archon (coleam00) integration for OKTIMAS.

Archon (coleam00) (unverified) [625] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coleam00/Archon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARCHON_COLEAM00_URL',)
_ARCHON_COLEAM00_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARCHON_COLEAM00_ENDPOINT = _val
        break
_ARCHON_COLEAM00_AVAILABLE = bool(_ARCHON_COLEAM00_ENDPOINT)
_ARCHON_COLEAM00_IMPORT_ERROR = None if _ARCHON_COLEAM00_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Archon (coleam00) adapter"
)


_logger = logging.getLogger("oktimas.archon_coleam00")


def is_archon_coleam00_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARCHON_COLEAM00_AVAILABLE


def archon_coleam00_memory_add(text: str, namespace: str = "archon_coleam00") -> str:
    """Store a note in the OKTIMAS memory layer under the Archon (coleam00) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def archon_coleam00_memory_search(query: str, namespace: str = "archon_coleam00", k: int = 3) -> list:
    """Search OKTIMAS memory for Archon (coleam00) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def archon_coleam00_get_info() -> dict:
    """Return Archon (coleam00) integration info for discovery/registry."""
    return {
        "name": "Archon (coleam00)",
        "repo": "https://github.com/coleam00/Archon",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARCHON_COLEAM00_AVAILABLE,
        "load_error": _ARCHON_COLEAM00_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_archon_coleam00_available",
            "archon_coleam00_memory_add",
            "archon_coleam00_memory_search",
        ],
    }


__all__ = [
    "is_archon_coleam00_available",
    "archon_coleam00_memory_add",
    "archon_coleam00_memory_search",
    "archon_coleam00_get_info",
]

if _ARCHON_COLEAM00_AVAILABLE:
    _logger.info("Archon (coleam00) adapter configured")
else:
    _logger.debug("Archon (coleam00) adapter not configured")
