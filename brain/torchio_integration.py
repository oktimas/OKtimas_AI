"""TorchIO integration for OKTIMAS.

TorchIO (unverified) [938] — optional Python package bridge with OKTIMAS memory.
https://github.com/TorchIO-project/torchio

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TORCHIO_AVAILABLE = False
_TORCHIO_IMPORT_ERROR = None
try:
    import torchio  # type: ignore
    _TORCHIO_AVAILABLE = True
    _TORCHIO_IMPORT_ERROR = None
except BaseException as exc:
    _TORCHIO_AVAILABLE = False
    _TORCHIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.torchio")
_ENV_REQUIRED = ()


def is_torchio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TORCHIO_AVAILABLE


def torchio_memory_add(text: str, namespace: str = "torchio") -> str:
    """Store a note in the OKTIMAS memory layer under the TorchIO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def torchio_memory_search(query: str, namespace: str = "torchio", k: int = 3) -> list:
    """Search OKTIMAS memory for TorchIO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def torchio_get_info() -> dict:
    """Return TorchIO integration info for discovery/registry."""
    info = {
        "name": "TorchIO",
        "repo": "https://github.com/TorchIO-project/torchio",
        "license": "unverified",
        "package": "torchio",
        "available": _TORCHIO_AVAILABLE,
        "load_error": _TORCHIO_IMPORT_ERROR,
        "capabilities": [
            "is_torchio_available",
            "torchio_memory_add",
            "torchio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_torchio_available",
    "torchio_memory_add",
    "torchio_memory_search",
    "torchio_get_info",
]

if _TORCHIO_AVAILABLE:
    _logger.info("TorchIO integration loaded")
else:
    _logger.debug("TorchIO not available - no-op bridge")
