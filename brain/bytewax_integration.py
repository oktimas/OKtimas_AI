"""Bytewax integration for OKTIMAS.

Bytewax (unverified) [425] — optional Python package bridge with OKTIMAS memory.
https://github.com/bytewax/bytewax

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BYTEWAX_AVAILABLE = False
_BYTEWAX_IMPORT_ERROR = None
try:
    import bytewax  # type: ignore
    _BYTEWAX_AVAILABLE = True
    _BYTEWAX_IMPORT_ERROR = None
except BaseException as exc:
    _BYTEWAX_AVAILABLE = False
    _BYTEWAX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.bytewax")
_ENV_REQUIRED = ('BYTEWAX_URL',)


def is_bytewax_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BYTEWAX_AVAILABLE


def bytewax_memory_add(text: str, namespace: str = "bytewax") -> str:
    """Store a note in the OKTIMAS memory layer under the Bytewax namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bytewax_memory_search(query: str, namespace: str = "bytewax", k: int = 3) -> list:
    """Search OKTIMAS memory for Bytewax notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bytewax_get_info() -> dict:
    """Return Bytewax integration info for discovery/registry."""
    info = {
        "name": "Bytewax",
        "repo": "https://github.com/bytewax/bytewax",
        "license": "unverified",
        "package": "bytewax",
        "available": _BYTEWAX_AVAILABLE,
        "load_error": _BYTEWAX_IMPORT_ERROR,
        "capabilities": [
            "is_bytewax_available",
            "bytewax_memory_add",
            "bytewax_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_bytewax_available",
    "bytewax_memory_add",
    "bytewax_memory_search",
    "bytewax_get_info",
]

if _BYTEWAX_AVAILABLE:
    _logger.info("Bytewax integration loaded")
else:
    _logger.debug("Bytewax not available - no-op bridge")
