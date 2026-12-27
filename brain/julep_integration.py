"""Julep integration for OKTIMAS.

Julep (Apache-2.0) [B17] — optional Python package bridge with OKTIMAS memory.
https://github.com/julep-ai/julep

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JULEP_AVAILABLE = False
_JULEP_IMPORT_ERROR = None
try:
    import julep  # type: ignore
    _JULEP_AVAILABLE = True
    _JULEP_IMPORT_ERROR = None
except Exception as exc:
    _JULEP_AVAILABLE = False
    _JULEP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.julep")
_ENV_REQUIRED = ()


def is_julep_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JULEP_AVAILABLE


def julep_memory_add(text: str, namespace: str = "julep") -> str:
    """Store a note in the OKTIMAS memory layer under the Julep namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def julep_memory_search(query: str, namespace: str = "julep", k: int = 3) -> list:
    """Search OKTIMAS memory for Julep notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def julep_get_info() -> dict:
    """Return Julep integration info for discovery/registry."""
    info = {
        "name": "Julep",
        "repo": "https://github.com/julep-ai/julep",
        "license": "Apache-2.0",
        "package": "julep",
        "available": _JULEP_AVAILABLE,
        "load_error": _JULEP_IMPORT_ERROR,
        "capabilities": [
            "is_julep_available",
            "julep_memory_add",
            "julep_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_julep_available",
    "julep_memory_add",
    "julep_memory_search",
    "julep_get_info",
]

if _JULEP_AVAILABLE:
    _logger.info("Julep integration loaded")
else:
    _logger.debug("Julep not available - no-op bridge")
