"""DiffMem integration for OKTIMAS.

DiffMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/growth-kinetics/diffmem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIFFMEM_URL',)
_DIFFMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIFFMEM_ENDPOINT = _val
        break
_DIFFMEM_AVAILABLE = bool(_DIFFMEM_ENDPOINT)
_DIFFMEM_IMPORT_ERROR = None if _DIFFMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DiffMem adapter"
)


_logger = logging.getLogger("oktimas.diffmem")


def is_diffmem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIFFMEM_AVAILABLE


def diffmem_memory_add(text: str, namespace: str = "diffmem") -> str:
    """Store a note in the OKTIMAS memory layer under the DiffMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def diffmem_memory_search(query: str, namespace: str = "diffmem", k: int = 3) -> list:
    """Search OKTIMAS memory for DiffMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def diffmem_get_info() -> dict:
    """Return DiffMem integration info for discovery/registry."""
    return {
        "name": "DiffMem",
        "repo": "https://github.com/growth-kinetics/diffmem",
        "license": "unverified",
        "kind": "adapter",
        "available": _DIFFMEM_AVAILABLE,
        "load_error": _DIFFMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_diffmem_available",
            "diffmem_memory_add",
            "diffmem_memory_search",
        ],
    }


__all__ = [
    "is_diffmem_available",
    "diffmem_memory_add",
    "diffmem_memory_search",
    "diffmem_get_info",
]

if _DIFFMEM_AVAILABLE:
    _logger.info("DiffMem adapter configured")
else:
    _logger.debug("DiffMem adapter not configured")
