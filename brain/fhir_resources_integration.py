"""fhir.resources integration for OKTIMAS.

fhir.resources (BSD license) [953] — optional Python package bridge with OKTIMAS memory.
https://github.com/nazrulworld/fhir.resources

License: BSD license. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FHIR_RESOURCES_AVAILABLE = False
_FHIR_RESOURCES_IMPORT_ERROR = None
try:
    import fhir.resources  # type: ignore
    _FHIR_RESOURCES_AVAILABLE = True
    _FHIR_RESOURCES_IMPORT_ERROR = None
except BaseException as exc:
    _FHIR_RESOURCES_AVAILABLE = False
    _FHIR_RESOURCES_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fhir_resources")
_ENV_REQUIRED = ()


def is_fhir_resources_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FHIR_RESOURCES_AVAILABLE


def fhir_resources_memory_add(text: str, namespace: str = "fhir_resources") -> str:
    """Store a note in the OKTIMAS memory layer under the fhir.resources namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fhir_resources_memory_search(query: str, namespace: str = "fhir_resources", k: int = 3) -> list:
    """Search OKTIMAS memory for fhir.resources notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fhir_resources_get_info() -> dict:
    """Return fhir.resources integration info for discovery/registry."""
    info = {
        "name": "fhir.resources",
        "repo": "https://github.com/nazrulworld/fhir.resources",
        "license": "BSD license",
        "package": "fhir.resources",
        "available": _FHIR_RESOURCES_AVAILABLE,
        "load_error": _FHIR_RESOURCES_IMPORT_ERROR,
        "capabilities": [
            "is_fhir_resources_available",
            "fhir_resources_memory_add",
            "fhir_resources_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fhir_resources_available",
    "fhir_resources_memory_add",
    "fhir_resources_memory_search",
    "fhir_resources_get_info",
]

if _FHIR_RESOURCES_AVAILABLE:
    _logger.info("fhir.resources integration loaded")
else:
    _logger.debug("fhir.resources not available - no-op bridge")
