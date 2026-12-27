"""scoutsuite integration for OKTIMAS.

scoutsuite (GNU General Public License v2 (GPLv2)) [1592] — optional Python package bridge with OKTIMAS memory.
https://github.com/nccgroup/ScoutSuite

License: GNU General Public License v2 (GPLv2). Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCOUTSUITE_AVAILABLE = False
_SCOUTSUITE_IMPORT_ERROR = None
try:
    import scoutsuite  # type: ignore
    _SCOUTSUITE_AVAILABLE = True
    _SCOUTSUITE_IMPORT_ERROR = None
except BaseException as exc:
    _SCOUTSUITE_AVAILABLE = False
    _SCOUTSUITE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scoutsuite")
_ENV_REQUIRED = ()


def is_scoutsuite_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCOUTSUITE_AVAILABLE


def scoutsuite_memory_add(text: str, namespace: str = "scoutsuite") -> str:
    """Store a note in the OKTIMAS memory layer under the scoutsuite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scoutsuite_memory_search(query: str, namespace: str = "scoutsuite", k: int = 3) -> list:
    """Search OKTIMAS memory for scoutsuite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scoutsuite_get_info() -> dict:
    """Return scoutsuite integration info for discovery/registry."""
    info = {
        "name": "scoutsuite",
        "repo": "https://github.com/nccgroup/ScoutSuite",
        "license": "GNU General Public License v2 (GPLv2)",
        "package": "ScoutSuite",
        "available": _SCOUTSUITE_AVAILABLE,
        "load_error": _SCOUTSUITE_IMPORT_ERROR,
        "capabilities": [
            "is_scoutsuite_available",
            "scoutsuite_memory_add",
            "scoutsuite_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scoutsuite_available",
    "scoutsuite_memory_add",
    "scoutsuite_memory_search",
    "scoutsuite_get_info",
]

if _SCOUTSUITE_AVAILABLE:
    _logger.info("scoutsuite integration loaded")
else:
    _logger.debug("scoutsuite not available - no-op bridge")
