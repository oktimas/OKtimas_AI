"""Z3 integration for OKTIMAS.

Z3 (MIT License) [1055] — optional Python package bridge with OKTIMAS memory.
https://github.com/Z3Prover/z3

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_Z3_AVAILABLE = False
_Z3_IMPORT_ERROR = None
try:
    import z3  # type: ignore
    _Z3_AVAILABLE = True
    _Z3_IMPORT_ERROR = None
except BaseException as exc:
    _Z3_AVAILABLE = False
    _Z3_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.z3")
_ENV_REQUIRED = ()


def is_z3_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _Z3_AVAILABLE


def z3_memory_add(text: str, namespace: str = "z3") -> str:
    """Store a note in the OKTIMAS memory layer under the Z3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def z3_memory_search(query: str, namespace: str = "z3", k: int = 3) -> list:
    """Search OKTIMAS memory for Z3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def z3_get_info() -> dict:
    """Return Z3 integration info for discovery/registry."""
    info = {
        "name": "Z3",
        "repo": "https://github.com/Z3Prover/z3",
        "license": "MIT License",
        "package": "z3-solver",
        "available": _Z3_AVAILABLE,
        "load_error": _Z3_IMPORT_ERROR,
        "capabilities": [
            "is_z3_available",
            "z3_memory_add",
            "z3_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_z3_available",
    "z3_memory_add",
    "z3_memory_search",
    "z3_get_info",
]

if _Z3_AVAILABLE:
    _logger.info("Z3 integration loaded")
else:
    _logger.debug("Z3 not available - no-op bridge")
