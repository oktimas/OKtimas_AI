"""AtomMem integration for OKTIMAS.

AtomMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MINE-USTC/AtomMem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ATOMMEM_URL',)
_ATOMMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATOMMEM_ENDPOINT = _val
        break
_ATOMMEM_AVAILABLE = bool(_ATOMMEM_ENDPOINT)
_ATOMMEM_IMPORT_ERROR = None if _ATOMMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AtomMem adapter"
)


_logger = logging.getLogger("oktimas.atommem")


def is_atommem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATOMMEM_AVAILABLE


def atommem_memory_add(text: str, namespace: str = "atommem") -> str:
    """Store a note in the OKTIMAS memory layer under the AtomMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atommem_memory_search(query: str, namespace: str = "atommem", k: int = 3) -> list:
    """Search OKTIMAS memory for AtomMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atommem_get_info() -> dict:
    """Return AtomMem integration info for discovery/registry."""
    return {
        "name": "AtomMem",
        "repo": "https://github.com/MINE-USTC/AtomMem",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATOMMEM_AVAILABLE,
        "load_error": _ATOMMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_atommem_available",
            "atommem_memory_add",
            "atommem_memory_search",
        ],
    }


__all__ = [
    "is_atommem_available",
    "atommem_memory_add",
    "atommem_memory_search",
    "atommem_get_info",
]

if _ATOMMEM_AVAILABLE:
    _logger.info("AtomMem adapter configured")
else:
    _logger.debug("AtomMem adapter not configured")
