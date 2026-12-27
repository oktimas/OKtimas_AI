"""ChimeraOS/chimeraos integration for OKTIMAS.

ChimeraOS/chimeraos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ChimeraOS/chimeraos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHIMERAOS_CHIMERAOS_URL',)
_CHIMERAOS_CHIMERAOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHIMERAOS_CHIMERAOS_ENDPOINT = _val
        break
_CHIMERAOS_CHIMERAOS_AVAILABLE = bool(_CHIMERAOS_CHIMERAOS_ENDPOINT)
_CHIMERAOS_CHIMERAOS_IMPORT_ERROR = None if _CHIMERAOS_CHIMERAOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChimeraOS/chimeraos adapter"
)


_logger = logging.getLogger("oktimas.chimeraos_chimeraos")


def is_chimeraos_chimeraos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHIMERAOS_CHIMERAOS_AVAILABLE


def chimeraos_chimeraos_memory_add(text: str, namespace: str = "chimeraos_chimeraos") -> str:
    """Store a note in the OKTIMAS memory layer under the ChimeraOS/chimeraos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chimeraos_chimeraos_memory_search(query: str, namespace: str = "chimeraos_chimeraos", k: int = 3) -> list:
    """Search OKTIMAS memory for ChimeraOS/chimeraos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chimeraos_chimeraos_get_info() -> dict:
    """Return ChimeraOS/chimeraos integration info for discovery/registry."""
    return {
        "name": "ChimeraOS/chimeraos",
        "repo": "https://github.com/ChimeraOS/chimeraos",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHIMERAOS_CHIMERAOS_AVAILABLE,
        "load_error": _CHIMERAOS_CHIMERAOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chimeraos_chimeraos_available",
            "chimeraos_chimeraos_memory_add",
            "chimeraos_chimeraos_memory_search",
        ],
    }


__all__ = [
    "is_chimeraos_chimeraos_available",
    "chimeraos_chimeraos_memory_add",
    "chimeraos_chimeraos_memory_search",
    "chimeraos_chimeraos_get_info",
]

if _CHIMERAOS_CHIMERAOS_AVAILABLE:
    _logger.info("ChimeraOS/chimeraos adapter configured")
else:
    _logger.debug("ChimeraOS/chimeraos adapter not configured")
