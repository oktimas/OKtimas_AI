"""Mythril integration for OKTIMAS.

Mythril (MIT) [625] — optional Python package bridge with OKTIMAS memory.
https://github.com/ConsenSysDiligence/mythril

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MYTHRIL_AVAILABLE = False
_MYTHRIL_IMPORT_ERROR = None
try:
    import mythril  # type: ignore
    _MYTHRIL_AVAILABLE = True
    _MYTHRIL_IMPORT_ERROR = None
except BaseException as exc:
    _MYTHRIL_AVAILABLE = False
    _MYTHRIL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mythril")
_ENV_REQUIRED = ()


def is_mythril_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MYTHRIL_AVAILABLE


def mythril_memory_add(text: str, namespace: str = "mythril") -> str:
    """Store a note in the OKTIMAS memory layer under the Mythril namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mythril_memory_search(query: str, namespace: str = "mythril", k: int = 3) -> list:
    """Search OKTIMAS memory for Mythril notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mythril_get_info() -> dict:
    """Return Mythril integration info for discovery/registry."""
    info = {
        "name": "Mythril",
        "repo": "https://github.com/ConsenSysDiligence/mythril",
        "license": "MIT",
        "package": "mythril",
        "available": _MYTHRIL_AVAILABLE,
        "load_error": _MYTHRIL_IMPORT_ERROR,
        "capabilities": [
            "is_mythril_available",
            "mythril_memory_add",
            "mythril_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mythril_available",
    "mythril_memory_add",
    "mythril_memory_search",
    "mythril_get_info",
]

if _MYTHRIL_AVAILABLE:
    _logger.info("Mythril integration loaded")
else:
    _logger.debug("Mythril not available - no-op bridge")
