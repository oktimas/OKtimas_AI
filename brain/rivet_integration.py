"""Rivet integration for OKTIMAS.

Rivet (MIT) [B19] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Ironclad/rivet

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RIVET_DIR',)
_RIVET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RIVET_ENDPOINT = _val
        break
_RIVET_AVAILABLE = bool(_RIVET_ENDPOINT)
_RIVET_IMPORT_ERROR = None if _RIVET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rivet adapter"
)


_logger = logging.getLogger("oktimas.rivet")


def is_rivet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RIVET_AVAILABLE


def rivet_memory_add(text: str, namespace: str = "rivet") -> str:
    """Store a note in the OKTIMAS memory layer under the Rivet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rivet_memory_search(query: str, namespace: str = "rivet", k: int = 3) -> list:
    """Search OKTIMAS memory for Rivet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rivet_get_info() -> dict:
    """Return Rivet integration info for discovery/registry."""
    return {
        "name": "Rivet",
        "repo": "https://github.com/Ironclad/rivet",
        "license": "MIT",
        "kind": "adapter",
        "available": _RIVET_AVAILABLE,
        "load_error": _RIVET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rivet_available",
            "rivet_memory_add",
            "rivet_memory_search",
        ],
    }


__all__ = [
    "is_rivet_available",
    "rivet_memory_add",
    "rivet_memory_search",
    "rivet_get_info",
]

if _RIVET_AVAILABLE:
    _logger.info("Rivet adapter configured")
else:
    _logger.debug("Rivet adapter not configured")
