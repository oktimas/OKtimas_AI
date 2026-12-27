"""REINVENT4 integration for OKTIMAS.

REINVENT4 (unverified) [981] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MolecularAI/REINVENT4

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REINVENT4_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REINVENT4_ENDPOINT = _val
        break
_REINVENT4_AVAILABLE = bool(_REINVENT4_ENDPOINT)
_REINVENT4_IMPORT_ERROR = None if _REINVENT4_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the REINVENT4 adapter"
)


_logger = logging.getLogger("oktimas.reinvent4")


def is_reinvent4_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REINVENT4_AVAILABLE


def reinvent4_memory_add(text: str, namespace: str = "reinvent4") -> str:
    """Store a note in the OKTIMAS memory layer under the REINVENT4 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reinvent4_memory_search(query: str, namespace: str = "reinvent4", k: int = 3) -> list:
    """Search OKTIMAS memory for REINVENT4 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reinvent4_get_info() -> dict:
    """Return REINVENT4 integration info for discovery/registry."""
    return {
        "name": "REINVENT4",
        "repo": "https://github.com/MolecularAI/REINVENT4",
        "license": "unverified",
        "kind": "adapter",
        "available": _REINVENT4_AVAILABLE,
        "load_error": _REINVENT4_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reinvent4_available",
            "reinvent4_memory_add",
            "reinvent4_memory_search",
        ],
    }


__all__ = [
    "is_reinvent4_available",
    "reinvent4_memory_add",
    "reinvent4_memory_search",
    "reinvent4_get_info",
]

if _REINVENT4_AVAILABLE:
    _logger.info("REINVENT4 adapter configured")
else:
    _logger.debug("REINVENT4 adapter not configured")
