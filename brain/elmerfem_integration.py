"""Elmer FEM integration for OKTIMAS.

Elmer FEM (unverified) [885] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ElmerCSC/elmerfem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ELMERFEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELMERFEM_ENDPOINT = _val
        break
_ELMERFEM_AVAILABLE = bool(_ELMERFEM_ENDPOINT)
_ELMERFEM_IMPORT_ERROR = None if _ELMERFEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Elmer FEM adapter"
)


_logger = logging.getLogger("oktimas.elmerfem")


def is_elmerfem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELMERFEM_AVAILABLE


def elmerfem_memory_add(text: str, namespace: str = "elmerfem") -> str:
    """Store a note in the OKTIMAS memory layer under the Elmer FEM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elmerfem_memory_search(query: str, namespace: str = "elmerfem", k: int = 3) -> list:
    """Search OKTIMAS memory for Elmer FEM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elmerfem_get_info() -> dict:
    """Return Elmer FEM integration info for discovery/registry."""
    return {
        "name": "Elmer FEM",
        "repo": "https://github.com/ElmerCSC/elmerfem",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELMERFEM_AVAILABLE,
        "load_error": _ELMERFEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elmerfem_available",
            "elmerfem_memory_add",
            "elmerfem_memory_search",
        ],
    }


__all__ = [
    "is_elmerfem_available",
    "elmerfem_memory_add",
    "elmerfem_memory_search",
    "elmerfem_get_info",
]

if _ELMERFEM_AVAILABLE:
    _logger.info("Elmer FEM adapter configured")
else:
    _logger.debug("Elmer FEM adapter not configured")
