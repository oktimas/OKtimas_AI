"""VoltAgent integration for OKTIMAS.

VoltAgent (MIT) [285] — optional Python package bridge with OKTIMAS memory.
https://github.com/VoltAgent/voltagent

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VOLTAGENT_AVAILABLE = False
_VOLTAGENT_IMPORT_ERROR = None
try:
    import voltagent  # type: ignore
    _VOLTAGENT_AVAILABLE = True
    _VOLTAGENT_IMPORT_ERROR = None
except BaseException as exc:
    _VOLTAGENT_AVAILABLE = False
    _VOLTAGENT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.voltagent")
_ENV_REQUIRED = ('VOLTAGENT_URL',)


def is_voltagent_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VOLTAGENT_AVAILABLE


def voltagent_memory_add(text: str, namespace: str = "voltagent") -> str:
    """Store a note in the OKTIMAS memory layer under the VoltAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def voltagent_memory_search(query: str, namespace: str = "voltagent", k: int = 3) -> list:
    """Search OKTIMAS memory for VoltAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def voltagent_get_info() -> dict:
    """Return VoltAgent integration info for discovery/registry."""
    info = {
        "name": "VoltAgent",
        "repo": "https://github.com/VoltAgent/voltagent",
        "license": "MIT",
        "package": "voltagent",
        "available": _VOLTAGENT_AVAILABLE,
        "load_error": _VOLTAGENT_IMPORT_ERROR,
        "capabilities": [
            "is_voltagent_available",
            "voltagent_memory_add",
            "voltagent_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_voltagent_available",
    "voltagent_memory_add",
    "voltagent_memory_search",
    "voltagent_get_info",
]

if _VOLTAGENT_AVAILABLE:
    _logger.info("VoltAgent integration loaded")
else:
    _logger.debug("VoltAgent not available - no-op bridge")
