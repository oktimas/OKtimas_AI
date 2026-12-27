"""Infisical integration for OKTIMAS.

Infisical (MIT License) [422] — optional Python package bridge with OKTIMAS memory.
https://github.com/Infisical/infisical

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INFISICAL_AVAILABLE = False
_INFISICAL_IMPORT_ERROR = None
try:
    import infisical  # type: ignore
    _INFISICAL_AVAILABLE = True
    _INFISICAL_IMPORT_ERROR = None
except BaseException as exc:
    _INFISICAL_AVAILABLE = False
    _INFISICAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.infisical")
_ENV_REQUIRED = ()


def is_infisical_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INFISICAL_AVAILABLE


def infisical_memory_add(text: str, namespace: str = "infisical") -> str:
    """Store a note in the OKTIMAS memory layer under the Infisical namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def infisical_memory_search(query: str, namespace: str = "infisical", k: int = 3) -> list:
    """Search OKTIMAS memory for Infisical notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def infisical_get_info() -> dict:
    """Return Infisical integration info for discovery/registry."""
    info = {
        "name": "Infisical",
        "repo": "https://github.com/Infisical/infisical",
        "license": "MIT License",
        "package": "infisical",
        "available": _INFISICAL_AVAILABLE,
        "load_error": _INFISICAL_IMPORT_ERROR,
        "capabilities": [
            "is_infisical_available",
            "infisical_memory_add",
            "infisical_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_infisical_available",
    "infisical_memory_add",
    "infisical_memory_search",
    "infisical_get_info",
]

if _INFISICAL_AVAILABLE:
    _logger.info("Infisical integration loaded")
else:
    _logger.debug("Infisical not available - no-op bridge")
