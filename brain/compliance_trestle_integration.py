"""compliance-trestle integration for OKTIMAS.

compliance-trestle (Apache Software License) [1584] — optional Python package bridge with OKTIMAS memory.
https://github.com/oscal-compass/compliance-trestle

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_COMPLIANCE_TRESTLE_AVAILABLE = False
_COMPLIANCE_TRESTLE_IMPORT_ERROR = None
try:
    import compliance_trestle  # type: ignore
    _COMPLIANCE_TRESTLE_AVAILABLE = True
    _COMPLIANCE_TRESTLE_IMPORT_ERROR = None
except BaseException as exc:
    _COMPLIANCE_TRESTLE_AVAILABLE = False
    _COMPLIANCE_TRESTLE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.compliance_trestle")
_ENV_REQUIRED = ()


def is_compliance_trestle_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _COMPLIANCE_TRESTLE_AVAILABLE


def compliance_trestle_memory_add(text: str, namespace: str = "compliance_trestle") -> str:
    """Store a note in the OKTIMAS memory layer under the compliance-trestle namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def compliance_trestle_memory_search(query: str, namespace: str = "compliance_trestle", k: int = 3) -> list:
    """Search OKTIMAS memory for compliance-trestle notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def compliance_trestle_get_info() -> dict:
    """Return compliance-trestle integration info for discovery/registry."""
    info = {
        "name": "compliance-trestle",
        "repo": "https://github.com/oscal-compass/compliance-trestle",
        "license": "Apache Software License",
        "package": "compliance-trestle",
        "available": _COMPLIANCE_TRESTLE_AVAILABLE,
        "load_error": _COMPLIANCE_TRESTLE_IMPORT_ERROR,
        "capabilities": [
            "is_compliance_trestle_available",
            "compliance_trestle_memory_add",
            "compliance_trestle_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_compliance_trestle_available",
    "compliance_trestle_memory_add",
    "compliance_trestle_memory_search",
    "compliance_trestle_get_info",
]

if _COMPLIANCE_TRESTLE_AVAILABLE:
    _logger.info("compliance-trestle integration loaded")
else:
    _logger.debug("compliance-trestle not available - no-op bridge")
