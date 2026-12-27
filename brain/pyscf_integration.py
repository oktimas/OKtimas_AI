"""PySCF integration for OKTIMAS.

PySCF (Apache-2.0) [984] — optional Python package bridge with OKTIMAS memory.
https://github.com/pyscf/pyscf

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYSCF_AVAILABLE = False
_PYSCF_IMPORT_ERROR = None
try:
    import pyscf  # type: ignore
    _PYSCF_AVAILABLE = True
    _PYSCF_IMPORT_ERROR = None
except BaseException as exc:
    _PYSCF_AVAILABLE = False
    _PYSCF_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyscf")
_ENV_REQUIRED = ()


def is_pyscf_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYSCF_AVAILABLE


def pyscf_memory_add(text: str, namespace: str = "pyscf") -> str:
    """Store a note in the OKTIMAS memory layer under the PySCF namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyscf_memory_search(query: str, namespace: str = "pyscf", k: int = 3) -> list:
    """Search OKTIMAS memory for PySCF notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyscf_get_info() -> dict:
    """Return PySCF integration info for discovery/registry."""
    info = {
        "name": "PySCF",
        "repo": "https://github.com/pyscf/pyscf",
        "license": "Apache-2.0",
        "package": "pyscf",
        "available": _PYSCF_AVAILABLE,
        "load_error": _PYSCF_IMPORT_ERROR,
        "capabilities": [
            "is_pyscf_available",
            "pyscf_memory_add",
            "pyscf_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyscf_available",
    "pyscf_memory_add",
    "pyscf_memory_search",
    "pyscf_get_info",
]

if _PYSCF_AVAILABLE:
    _logger.info("PySCF integration loaded")
else:
    _logger.debug("PySCF not available - no-op bridge")
