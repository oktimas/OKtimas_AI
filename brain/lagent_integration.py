"""Lagent integration for OKTIMAS.

Lagent (Apache-2.0) [B7] — optional Python package bridge with OKTIMAS memory.
https://github.com/InternLM/lagent

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LAGENT_AVAILABLE = False
_LAGENT_IMPORT_ERROR = None
try:
    import lagent  # type: ignore
    _LAGENT_AVAILABLE = True
    _LAGENT_IMPORT_ERROR = None
except Exception as exc:
    _LAGENT_AVAILABLE = False
    _LAGENT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lagent")
_ENV_REQUIRED = ()


def is_lagent_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LAGENT_AVAILABLE


def lagent_memory_add(text: str, namespace: str = "lagent") -> str:
    """Store a note in the OKTIMAS memory layer under the Lagent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lagent_memory_search(query: str, namespace: str = "lagent", k: int = 3) -> list:
    """Search OKTIMAS memory for Lagent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lagent_get_info() -> dict:
    """Return Lagent integration info for discovery/registry."""
    info = {
        "name": "Lagent",
        "repo": "https://github.com/InternLM/lagent",
        "license": "Apache-2.0",
        "package": "lagent",
        "available": _LAGENT_AVAILABLE,
        "load_error": _LAGENT_IMPORT_ERROR,
        "capabilities": [
            "is_lagent_available",
            "lagent_memory_add",
            "lagent_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lagent_available",
    "lagent_memory_add",
    "lagent_memory_search",
    "lagent_get_info",
]

if _LAGENT_AVAILABLE:
    _logger.info("Lagent integration loaded")
else:
    _logger.debug("Lagent not available - no-op bridge")
