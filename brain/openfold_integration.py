"""OpenFold integration for OKTIMAS.

OpenFold (Apache License, Version 2.0) [999] — optional Python package bridge with OKTIMAS memory.
https://github.com/aqlaboratory/openfold

License: Apache License, Version 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENFOLD_AVAILABLE = False
_OPENFOLD_IMPORT_ERROR = None
try:
    import openfold  # type: ignore
    _OPENFOLD_AVAILABLE = True
    _OPENFOLD_IMPORT_ERROR = None
except BaseException as exc:
    _OPENFOLD_AVAILABLE = False
    _OPENFOLD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openfold")
_ENV_REQUIRED = ()


def is_openfold_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENFOLD_AVAILABLE


def openfold_memory_add(text: str, namespace: str = "openfold") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenFold namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openfold_memory_search(query: str, namespace: str = "openfold", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenFold notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openfold_get_info() -> dict:
    """Return OpenFold integration info for discovery/registry."""
    info = {
        "name": "OpenFold",
        "repo": "https://github.com/aqlaboratory/openfold",
        "license": "Apache License, Version 2.0",
        "package": "openfold",
        "available": _OPENFOLD_AVAILABLE,
        "load_error": _OPENFOLD_IMPORT_ERROR,
        "capabilities": [
            "is_openfold_available",
            "openfold_memory_add",
            "openfold_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openfold_available",
    "openfold_memory_add",
    "openfold_memory_search",
    "openfold_get_info",
]

if _OPENFOLD_AVAILABLE:
    _logger.info("OpenFold integration loaded")
else:
    _logger.debug("OpenFold not available - no-op bridge")
