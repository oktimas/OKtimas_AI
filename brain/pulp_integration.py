"""PuLP integration for OKTIMAS.

Linear programming modelling.
https://github.com/coin-or/pulp

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PULP_AVAILABLE = False
_PULP_IMPORT_ERROR = None
try:
    import pulp  # type: ignore
    _PULP_AVAILABLE = True
    _PULP_IMPORT_ERROR = None
except Exception as exc:
    _PULP_AVAILABLE = False
    _PULP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pulp")
_ENV_REQUIRED = ()


def is_pulp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PULP_AVAILABLE


def pulp_memory_add(text: str, namespace: str = "pulp") -> str:
    """Store a note in the OKTIMAS memory layer under the PuLP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pulp_memory_search(query: str, namespace: str = "pulp", k: int = 3) -> list:
    """Search OKTIMAS memory for PuLP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pulp_get_info() -> dict:
    """Return PuLP integration info for discovery/registry."""
    info = {
        "name": "PuLP",
        "repo": "https://github.com/coin-or/pulp",
        "license": "MIT",
        "package": "PuLP",
        "available": _PULP_AVAILABLE,
        "load_error": _PULP_IMPORT_ERROR,
        "capabilities": [
            "is_pulp_available",
            "pulp_memory_add",
            "pulp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pulp_available",
    "pulp_memory_add",
    "pulp_memory_search",
    "pulp_get_info",
]

if _PULP_AVAILABLE:
    _logger.info("PuLP integration loaded")
else:
    _logger.debug("PuLP not available - no-op bridge")
