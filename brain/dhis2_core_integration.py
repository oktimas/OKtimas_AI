"""DHIS2 integration for OKTIMAS.

DHIS2 (BSD-3-Clause) [949] — optional Python package bridge with OKTIMAS memory.
https://github.com/dhis2/dhis2-core

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DHIS2_CORE_AVAILABLE = False
_DHIS2_CORE_IMPORT_ERROR = None
try:
    import dhis2  # type: ignore
    _DHIS2_CORE_AVAILABLE = True
    _DHIS2_CORE_IMPORT_ERROR = None
except BaseException as exc:
    _DHIS2_CORE_AVAILABLE = False
    _DHIS2_CORE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dhis2_core")
_ENV_REQUIRED = ()


def is_dhis2_core_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DHIS2_CORE_AVAILABLE


def dhis2_core_memory_add(text: str, namespace: str = "dhis2_core") -> str:
    """Store a note in the OKTIMAS memory layer under the DHIS2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dhis2_core_memory_search(query: str, namespace: str = "dhis2_core", k: int = 3) -> list:
    """Search OKTIMAS memory for DHIS2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dhis2_core_get_info() -> dict:
    """Return DHIS2 integration info for discovery/registry."""
    info = {
        "name": "DHIS2",
        "repo": "https://github.com/dhis2/dhis2-core",
        "license": "BSD-3-Clause",
        "package": "dhis2",
        "available": _DHIS2_CORE_AVAILABLE,
        "load_error": _DHIS2_CORE_IMPORT_ERROR,
        "capabilities": [
            "is_dhis2_core_available",
            "dhis2_core_memory_add",
            "dhis2_core_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dhis2_core_available",
    "dhis2_core_memory_add",
    "dhis2_core_memory_search",
    "dhis2_core_get_info",
]

if _DHIS2_CORE_AVAILABLE:
    _logger.info("DHIS2 integration loaded")
else:
    _logger.debug("DHIS2 not available - no-op bridge")
