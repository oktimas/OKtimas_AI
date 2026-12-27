"""C integration for OKTIMAS.

C (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheAlgorithms/C

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('C_URL',)
_C_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _C_ENDPOINT = _val
        break
_C_AVAILABLE = bool(_C_ENDPOINT)
_C_IMPORT_ERROR = None if _C_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the C adapter"
)


_logger = logging.getLogger("oktimas.c")


def is_c_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _C_AVAILABLE


def c_memory_add(text: str, namespace: str = "c") -> str:
    """Store a note in the OKTIMAS memory layer under the C namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def c_memory_search(query: str, namespace: str = "c", k: int = 3) -> list:
    """Search OKTIMAS memory for C notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def c_get_info() -> dict:
    """Return C integration info for discovery/registry."""
    return {
        "name": "C",
        "repo": "https://github.com/TheAlgorithms/C",
        "license": "unverified",
        "kind": "adapter",
        "available": _C_AVAILABLE,
        "load_error": _C_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_c_available",
            "c_memory_add",
            "c_memory_search",
        ],
    }


__all__ = [
    "is_c_available",
    "c_memory_add",
    "c_memory_search",
    "c_get_info",
]

if _C_AVAILABLE:
    _logger.info("C adapter configured")
else:
    _logger.debug("C adapter not configured")
