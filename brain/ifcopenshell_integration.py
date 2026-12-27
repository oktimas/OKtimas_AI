"""IfcOpenShell integration for OKTIMAS.

IFC/BIM geometry and data toolkit.
https://github.com/IfcOpenShell/IfcOpenShell

License: LGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_IFCOPENSHELL_AVAILABLE = False
_IFCOPENSHELL_IMPORT_ERROR = None
try:
    import ifcopenshell  # type: ignore
    _IFCOPENSHELL_AVAILABLE = True
    _IFCOPENSHELL_IMPORT_ERROR = None
except Exception as exc:
    _IFCOPENSHELL_AVAILABLE = False
    _IFCOPENSHELL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ifcopenshell")
_ENV_REQUIRED = ()


def is_ifcopenshell_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _IFCOPENSHELL_AVAILABLE


def ifcopenshell_memory_add(text: str, namespace: str = "ifcopenshell") -> str:
    """Store a note in the OKTIMAS memory layer under the IfcOpenShell namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ifcopenshell_memory_search(query: str, namespace: str = "ifcopenshell", k: int = 3) -> list:
    """Search OKTIMAS memory for IfcOpenShell notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ifcopenshell_get_info() -> dict:
    """Return IfcOpenShell integration info for discovery/registry."""
    info = {
        "name": "IfcOpenShell",
        "repo": "https://github.com/IfcOpenShell/IfcOpenShell",
        "license": "LGPL-3.0",
        "package": "ifcopenshell",
        "available": _IFCOPENSHELL_AVAILABLE,
        "load_error": _IFCOPENSHELL_IMPORT_ERROR,
        "capabilities": [
            "is_ifcopenshell_available",
            "ifcopenshell_memory_add",
            "ifcopenshell_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ifcopenshell_available",
    "ifcopenshell_memory_add",
    "ifcopenshell_memory_search",
    "ifcopenshell_get_info",
]

if _IFCOPENSHELL_AVAILABLE:
    _logger.info("IfcOpenShell integration loaded")
else:
    _logger.debug("IfcOpenShell not available - no-op bridge")
