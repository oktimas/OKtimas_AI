"""pymatgen integration for OKTIMAS.

Materials science analysis toolkit.
https://github.com/materialsproject/pymatgen

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYMATGEN_AVAILABLE = False
_PYMATGEN_IMPORT_ERROR = None
try:
    import pymatgen  # type: ignore
    _PYMATGEN_AVAILABLE = True
    _PYMATGEN_IMPORT_ERROR = None
except Exception as exc:
    _PYMATGEN_AVAILABLE = False
    _PYMATGEN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pymatgen")
_ENV_REQUIRED = ()


def is_pymatgen_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYMATGEN_AVAILABLE


def pymatgen_memory_add(text: str, namespace: str = "pymatgen") -> str:
    """Store a note in the OKTIMAS memory layer under the pymatgen namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pymatgen_memory_search(query: str, namespace: str = "pymatgen", k: int = 3) -> list:
    """Search OKTIMAS memory for pymatgen notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pymatgen_get_info() -> dict:
    """Return pymatgen integration info for discovery/registry."""
    info = {
        "name": "pymatgen",
        "repo": "https://github.com/materialsproject/pymatgen",
        "license": "MIT",
        "package": "pymatgen",
        "available": _PYMATGEN_AVAILABLE,
        "load_error": _PYMATGEN_IMPORT_ERROR,
        "capabilities": [
            "is_pymatgen_available",
            "pymatgen_memory_add",
            "pymatgen_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pymatgen_available",
    "pymatgen_memory_add",
    "pymatgen_memory_search",
    "pymatgen_get_info",
]

if _PYMATGEN_AVAILABLE:
    _logger.info("pymatgen integration loaded")
else:
    _logger.debug("pymatgen not available - no-op bridge")
