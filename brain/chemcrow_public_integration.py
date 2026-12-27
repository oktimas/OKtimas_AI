"""ChemCrow integration for OKTIMAS.

ChemCrow (MIT) [1026] — optional Python package bridge with OKTIMAS memory.
https://github.com/ur-whitelab/chemcrow-public

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHEMCROW_PUBLIC_AVAILABLE = False
_CHEMCROW_PUBLIC_IMPORT_ERROR = None
try:
    import chemcrow  # type: ignore
    _CHEMCROW_PUBLIC_AVAILABLE = True
    _CHEMCROW_PUBLIC_IMPORT_ERROR = None
except BaseException as exc:
    _CHEMCROW_PUBLIC_AVAILABLE = False
    _CHEMCROW_PUBLIC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chemcrow_public")
_ENV_REQUIRED = ()


def is_chemcrow_public_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHEMCROW_PUBLIC_AVAILABLE


def chemcrow_public_memory_add(text: str, namespace: str = "chemcrow_public") -> str:
    """Store a note in the OKTIMAS memory layer under the ChemCrow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chemcrow_public_memory_search(query: str, namespace: str = "chemcrow_public", k: int = 3) -> list:
    """Search OKTIMAS memory for ChemCrow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chemcrow_public_get_info() -> dict:
    """Return ChemCrow integration info for discovery/registry."""
    info = {
        "name": "ChemCrow",
        "repo": "https://github.com/ur-whitelab/chemcrow-public",
        "license": "MIT",
        "package": "chemcrow",
        "available": _CHEMCROW_PUBLIC_AVAILABLE,
        "load_error": _CHEMCROW_PUBLIC_IMPORT_ERROR,
        "capabilities": [
            "is_chemcrow_public_available",
            "chemcrow_public_memory_add",
            "chemcrow_public_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chemcrow_public_available",
    "chemcrow_public_memory_add",
    "chemcrow_public_memory_search",
    "chemcrow_public_get_info",
]

if _CHEMCROW_PUBLIC_AVAILABLE:
    _logger.info("ChemCrow integration loaded")
else:
    _logger.debug("ChemCrow not available - no-op bridge")
