"""Brightway integration for OKTIMAS.

Brightway (BSD License) [814] — optional Python package bridge with OKTIMAS memory.
https://github.com/brightway-lca/brightway2

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BRIGHTWAY2_AVAILABLE = False
_BRIGHTWAY2_IMPORT_ERROR = None
try:
    import brightway2  # type: ignore
    _BRIGHTWAY2_AVAILABLE = True
    _BRIGHTWAY2_IMPORT_ERROR = None
except BaseException as exc:
    _BRIGHTWAY2_AVAILABLE = False
    _BRIGHTWAY2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.brightway2")
_ENV_REQUIRED = ()


def is_brightway2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BRIGHTWAY2_AVAILABLE


def brightway2_memory_add(text: str, namespace: str = "brightway2") -> str:
    """Store a note in the OKTIMAS memory layer under the Brightway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def brightway2_memory_search(query: str, namespace: str = "brightway2", k: int = 3) -> list:
    """Search OKTIMAS memory for Brightway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def brightway2_get_info() -> dict:
    """Return Brightway integration info for discovery/registry."""
    info = {
        "name": "Brightway",
        "repo": "https://github.com/brightway-lca/brightway2",
        "license": "BSD License",
        "package": "brightway2",
        "available": _BRIGHTWAY2_AVAILABLE,
        "load_error": _BRIGHTWAY2_IMPORT_ERROR,
        "capabilities": [
            "is_brightway2_available",
            "brightway2_memory_add",
            "brightway2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_brightway2_available",
    "brightway2_memory_add",
    "brightway2_memory_search",
    "brightway2_get_info",
]

if _BRIGHTWAY2_AVAILABLE:
    _logger.info("Brightway integration loaded")
else:
    _logger.debug("Brightway not available - no-op bridge")
