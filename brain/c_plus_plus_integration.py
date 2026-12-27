"""C-Plus-Plus integration for OKTIMAS.

C-Plus-Plus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheAlgorithms/C-Plus-Plus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('C_PLUS_PLUS_URL',)
_C_PLUS_PLUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _C_PLUS_PLUS_ENDPOINT = _val
        break
_C_PLUS_PLUS_AVAILABLE = bool(_C_PLUS_PLUS_ENDPOINT)
_C_PLUS_PLUS_IMPORT_ERROR = None if _C_PLUS_PLUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the C-Plus-Plus adapter"
)


_logger = logging.getLogger("oktimas.c_plus_plus")


def is_c_plus_plus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _C_PLUS_PLUS_AVAILABLE


def c_plus_plus_memory_add(text: str, namespace: str = "c_plus_plus") -> str:
    """Store a note in the OKTIMAS memory layer under the C-Plus-Plus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def c_plus_plus_memory_search(query: str, namespace: str = "c_plus_plus", k: int = 3) -> list:
    """Search OKTIMAS memory for C-Plus-Plus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def c_plus_plus_get_info() -> dict:
    """Return C-Plus-Plus integration info for discovery/registry."""
    return {
        "name": "C-Plus-Plus",
        "repo": "https://github.com/TheAlgorithms/C-Plus-Plus",
        "license": "unverified",
        "kind": "adapter",
        "available": _C_PLUS_PLUS_AVAILABLE,
        "load_error": _C_PLUS_PLUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_c_plus_plus_available",
            "c_plus_plus_memory_add",
            "c_plus_plus_memory_search",
        ],
    }


__all__ = [
    "is_c_plus_plus_available",
    "c_plus_plus_memory_add",
    "c_plus_plus_memory_search",
    "c_plus_plus_get_info",
]

if _C_PLUS_PLUS_AVAILABLE:
    _logger.info("C-Plus-Plus adapter configured")
else:
    _logger.debug("C-Plus-Plus adapter not configured")
