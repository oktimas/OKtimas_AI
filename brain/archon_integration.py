"""Archon integration for OKTIMAS.

Archon (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coleam00/Archon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARCHON_URL',)
_ARCHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARCHON_ENDPOINT = _val
        break
_ARCHON_AVAILABLE = bool(_ARCHON_ENDPOINT)
_ARCHON_IMPORT_ERROR = None if _ARCHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Archon adapter"
)


_logger = logging.getLogger("oktimas.archon")


def is_archon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARCHON_AVAILABLE


def archon_memory_add(text: str, namespace: str = "archon") -> str:
    """Store a note in the OKTIMAS memory layer under the Archon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def archon_memory_search(query: str, namespace: str = "archon", k: int = 3) -> list:
    """Search OKTIMAS memory for Archon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def archon_get_info() -> dict:
    """Return Archon integration info for discovery/registry."""
    return {
        "name": "Archon",
        "repo": "https://github.com/coleam00/Archon",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARCHON_AVAILABLE,
        "load_error": _ARCHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_archon_available",
            "archon_memory_add",
            "archon_memory_search",
        ],
    }


__all__ = [
    "is_archon_available",
    "archon_memory_add",
    "archon_memory_search",
    "archon_get_info",
]

if _ARCHON_AVAILABLE:
    _logger.info("Archon adapter configured")
else:
    _logger.debug("Archon adapter not configured")
