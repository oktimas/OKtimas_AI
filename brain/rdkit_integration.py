"""RDKit integration for OKTIMAS.

Cheminformatics toolkit.
https://github.com/rdkit/rdkit

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RDKIT_AVAILABLE = False
_RDKIT_IMPORT_ERROR = None
try:
    import rdkit  # type: ignore
    _RDKIT_AVAILABLE = True
    _RDKIT_IMPORT_ERROR = None
except Exception as exc:
    _RDKIT_AVAILABLE = False
    _RDKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rdkit")
_ENV_REQUIRED = ()


def is_rdkit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RDKIT_AVAILABLE


def rdkit_memory_add(text: str, namespace: str = "rdkit") -> str:
    """Store a note in the OKTIMAS memory layer under the RDKit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rdkit_memory_search(query: str, namespace: str = "rdkit", k: int = 3) -> list:
    """Search OKTIMAS memory for RDKit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rdkit_get_info() -> dict:
    """Return RDKit integration info for discovery/registry."""
    info = {
        "name": "RDKit",
        "repo": "https://github.com/rdkit/rdkit",
        "license": "BSD-3-Clause",
        "package": "rdkit",
        "available": _RDKIT_AVAILABLE,
        "load_error": _RDKIT_IMPORT_ERROR,
        "capabilities": [
            "is_rdkit_available",
            "rdkit_memory_add",
            "rdkit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rdkit_available",
    "rdkit_memory_add",
    "rdkit_memory_search",
    "rdkit_get_info",
]

if _RDKIT_AVAILABLE:
    _logger.info("RDKit integration loaded")
else:
    _logger.debug("RDKit not available - no-op bridge")
