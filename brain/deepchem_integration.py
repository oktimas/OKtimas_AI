"""DeepChem integration for OKTIMAS.

Molecular machine learning.
https://github.com/deepchem/deepchem

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEEPCHEM_AVAILABLE = False
_DEEPCHEM_IMPORT_ERROR = None
try:
    import deepchem  # type: ignore
    _DEEPCHEM_AVAILABLE = True
    _DEEPCHEM_IMPORT_ERROR = None
except Exception as exc:
    _DEEPCHEM_AVAILABLE = False
    _DEEPCHEM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.deepchem")
_ENV_REQUIRED = ()


def is_deepchem_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEEPCHEM_AVAILABLE


def deepchem_memory_add(text: str, namespace: str = "deepchem") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepChem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepchem_memory_search(query: str, namespace: str = "deepchem", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepChem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepchem_get_info() -> dict:
    """Return DeepChem integration info for discovery/registry."""
    info = {
        "name": "DeepChem",
        "repo": "https://github.com/deepchem/deepchem",
        "license": "MIT",
        "package": "deepchem",
        "available": _DEEPCHEM_AVAILABLE,
        "load_error": _DEEPCHEM_IMPORT_ERROR,
        "capabilities": [
            "is_deepchem_available",
            "deepchem_memory_add",
            "deepchem_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_deepchem_available",
    "deepchem_memory_add",
    "deepchem_memory_search",
    "deepchem_get_info",
]

if _DEEPCHEM_AVAILABLE:
    _logger.info("DeepChem integration loaded")
else:
    _logger.debug("DeepChem not available - no-op bridge")
