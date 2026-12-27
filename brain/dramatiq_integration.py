"""Dramatiq integration for OKTIMAS.

Dramatiq (GNU Lesser General Public License v3 or later (LGPLv3+)) [551] — optional Python package bridge with OKTIMAS memory.
https://github.com/Bogdanp/dramatiq

License: GNU Lesser General Public License v3 or later (LGPLv3+). Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DRAMATIQ_AVAILABLE = False
_DRAMATIQ_IMPORT_ERROR = None
try:
    import dramatiq  # type: ignore
    _DRAMATIQ_AVAILABLE = True
    _DRAMATIQ_IMPORT_ERROR = None
except BaseException as exc:
    _DRAMATIQ_AVAILABLE = False
    _DRAMATIQ_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dramatiq")
_ENV_REQUIRED = ()


def is_dramatiq_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DRAMATIQ_AVAILABLE


def dramatiq_memory_add(text: str, namespace: str = "dramatiq") -> str:
    """Store a note in the OKTIMAS memory layer under the Dramatiq namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dramatiq_memory_search(query: str, namespace: str = "dramatiq", k: int = 3) -> list:
    """Search OKTIMAS memory for Dramatiq notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dramatiq_get_info() -> dict:
    """Return Dramatiq integration info for discovery/registry."""
    info = {
        "name": "Dramatiq",
        "repo": "https://github.com/Bogdanp/dramatiq",
        "license": "GNU Lesser General Public License v3 or later (LGPLv3+)",
        "package": "dramatiq",
        "available": _DRAMATIQ_AVAILABLE,
        "load_error": _DRAMATIQ_IMPORT_ERROR,
        "capabilities": [
            "is_dramatiq_available",
            "dramatiq_memory_add",
            "dramatiq_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dramatiq_available",
    "dramatiq_memory_add",
    "dramatiq_memory_search",
    "dramatiq_get_info",
]

if _DRAMATIQ_AVAILABLE:
    _logger.info("Dramatiq integration loaded")
else:
    _logger.debug("Dramatiq not available - no-op bridge")
