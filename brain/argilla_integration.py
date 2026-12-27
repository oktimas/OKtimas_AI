"""Argilla integration for OKTIMAS.

Argilla (Apache-2.0) [B337] — optional Python package bridge with OKTIMAS memory.
https://github.com/argilla-io/argilla

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ARGILLA_AVAILABLE = False
_ARGILLA_IMPORT_ERROR = None
try:
    import argilla  # type: ignore
    _ARGILLA_AVAILABLE = True
    _ARGILLA_IMPORT_ERROR = None
except Exception as exc:
    _ARGILLA_AVAILABLE = False
    _ARGILLA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.argilla")
_ENV_REQUIRED = ('ARGILLA_URL',)


def is_argilla_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ARGILLA_AVAILABLE


def argilla_memory_add(text: str, namespace: str = "argilla") -> str:
    """Store a note in the OKTIMAS memory layer under the Argilla namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def argilla_memory_search(query: str, namespace: str = "argilla", k: int = 3) -> list:
    """Search OKTIMAS memory for Argilla notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def argilla_get_info() -> dict:
    """Return Argilla integration info for discovery/registry."""
    info = {
        "name": "Argilla",
        "repo": "https://github.com/argilla-io/argilla",
        "license": "Apache-2.0",
        "package": "argilla",
        "available": _ARGILLA_AVAILABLE,
        "load_error": _ARGILLA_IMPORT_ERROR,
        "capabilities": [
            "is_argilla_available",
            "argilla_memory_add",
            "argilla_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_argilla_available",
    "argilla_memory_add",
    "argilla_memory_search",
    "argilla_get_info",
]

if _ARGILLA_AVAILABLE:
    _logger.info("Argilla integration loaded")
else:
    _logger.debug("Argilla not available - no-op bridge")
