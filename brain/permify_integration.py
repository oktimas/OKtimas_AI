"""Permify integration for OKTIMAS.

Permify (AGPL-3.0 license) [261] — optional Python package bridge with OKTIMAS memory.
https://github.com/Permify/permify

License: AGPL-3.0 license. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PERMIFY_AVAILABLE = False
_PERMIFY_IMPORT_ERROR = None
try:
    import permify  # type: ignore
    _PERMIFY_AVAILABLE = True
    _PERMIFY_IMPORT_ERROR = None
except BaseException as exc:
    _PERMIFY_AVAILABLE = False
    _PERMIFY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.permify")
_ENV_REQUIRED = ('PERMIFY_URL',)


def is_permify_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PERMIFY_AVAILABLE


def permify_memory_add(text: str, namespace: str = "permify") -> str:
    """Store a note in the OKTIMAS memory layer under the Permify namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def permify_memory_search(query: str, namespace: str = "permify", k: int = 3) -> list:
    """Search OKTIMAS memory for Permify notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def permify_get_info() -> dict:
    """Return Permify integration info for discovery/registry."""
    info = {
        "name": "Permify",
        "repo": "https://github.com/Permify/permify",
        "license": "AGPL-3.0 license",
        "package": "permify",
        "available": _PERMIFY_AVAILABLE,
        "load_error": _PERMIFY_IMPORT_ERROR,
        "capabilities": [
            "is_permify_available",
            "permify_memory_add",
            "permify_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_permify_available",
    "permify_memory_add",
    "permify_memory_search",
    "permify_get_info",
]

if _PERMIFY_AVAILABLE:
    _logger.info("Permify integration loaded")
else:
    _logger.debug("Permify not available - no-op bridge")
