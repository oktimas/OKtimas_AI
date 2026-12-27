"""PocketFlow integration for OKTIMAS.

PocketFlow (unverified) [335] — optional Python package bridge with OKTIMAS memory.
https://github.com/The-Pocket/PocketFlow

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_POCKETFLOW_AVAILABLE = False
_POCKETFLOW_IMPORT_ERROR = None
try:
    import pocketflow  # type: ignore
    _POCKETFLOW_AVAILABLE = True
    _POCKETFLOW_IMPORT_ERROR = None
except BaseException as exc:
    _POCKETFLOW_AVAILABLE = False
    _POCKETFLOW_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pocketflow")
_ENV_REQUIRED = ('POCKETFLOW_URL',)


def is_pocketflow_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _POCKETFLOW_AVAILABLE


def pocketflow_memory_add(text: str, namespace: str = "pocketflow") -> str:
    """Store a note in the OKTIMAS memory layer under the PocketFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pocketflow_memory_search(query: str, namespace: str = "pocketflow", k: int = 3) -> list:
    """Search OKTIMAS memory for PocketFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pocketflow_get_info() -> dict:
    """Return PocketFlow integration info for discovery/registry."""
    info = {
        "name": "PocketFlow",
        "repo": "https://github.com/The-Pocket/PocketFlow",
        "license": "unverified",
        "package": "pocketflow",
        "available": _POCKETFLOW_AVAILABLE,
        "load_error": _POCKETFLOW_IMPORT_ERROR,
        "capabilities": [
            "is_pocketflow_available",
            "pocketflow_memory_add",
            "pocketflow_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pocketflow_available",
    "pocketflow_memory_add",
    "pocketflow_memory_search",
    "pocketflow_get_info",
]

if _POCKETFLOW_AVAILABLE:
    _logger.info("PocketFlow integration loaded")
else:
    _logger.debug("PocketFlow not available - no-op bridge")
