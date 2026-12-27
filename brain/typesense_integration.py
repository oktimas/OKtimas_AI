"""Typesense integration for OKTIMAS.

Typesense (GPL-3.0) [B249] — optional Python package bridge with OKTIMAS memory.
https://github.com/typesense/typesense

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TYPESENSE_AVAILABLE = False
_TYPESENSE_IMPORT_ERROR = None
try:
    import typesense  # type: ignore
    _TYPESENSE_AVAILABLE = True
    _TYPESENSE_IMPORT_ERROR = None
except Exception as exc:
    _TYPESENSE_AVAILABLE = False
    _TYPESENSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.typesense")
_ENV_REQUIRED = ('TYPESENSE_URL',)


def is_typesense_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TYPESENSE_AVAILABLE


def typesense_memory_add(text: str, namespace: str = "typesense") -> str:
    """Store a note in the OKTIMAS memory layer under the Typesense namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def typesense_memory_search(query: str, namespace: str = "typesense", k: int = 3) -> list:
    """Search OKTIMAS memory for Typesense notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def typesense_get_info() -> dict:
    """Return Typesense integration info for discovery/registry."""
    info = {
        "name": "Typesense",
        "repo": "https://github.com/typesense/typesense",
        "license": "GPL-3.0",
        "package": "typesense",
        "available": _TYPESENSE_AVAILABLE,
        "load_error": _TYPESENSE_IMPORT_ERROR,
        "capabilities": [
            "is_typesense_available",
            "typesense_memory_add",
            "typesense_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_typesense_available",
    "typesense_memory_add",
    "typesense_memory_search",
    "typesense_get_info",
]

if _TYPESENSE_AVAILABLE:
    _logger.info("Typesense integration loaded")
else:
    _logger.debug("Typesense not available - no-op bridge")
