"""atomate2 integration for OKTIMAS.

Materials workflows on jobflow.
https://github.com/materialsproject/atomate2

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ATOMATE2_AVAILABLE = False
_ATOMATE2_IMPORT_ERROR = None
try:
    import atomate2  # type: ignore
    _ATOMATE2_AVAILABLE = True
    _ATOMATE2_IMPORT_ERROR = None
except Exception as exc:
    _ATOMATE2_AVAILABLE = False
    _ATOMATE2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.atomate2")
_ENV_REQUIRED = ()


def is_atomate2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ATOMATE2_AVAILABLE


def atomate2_memory_add(text: str, namespace: str = "atomate2") -> str:
    """Store a note in the OKTIMAS memory layer under the atomate2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atomate2_memory_search(query: str, namespace: str = "atomate2", k: int = 3) -> list:
    """Search OKTIMAS memory for atomate2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atomate2_get_info() -> dict:
    """Return atomate2 integration info for discovery/registry."""
    info = {
        "name": "atomate2",
        "repo": "https://github.com/materialsproject/atomate2",
        "license": "BSD-3-Clause",
        "package": "atomate2",
        "available": _ATOMATE2_AVAILABLE,
        "load_error": _ATOMATE2_IMPORT_ERROR,
        "capabilities": [
            "is_atomate2_available",
            "atomate2_memory_add",
            "atomate2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_atomate2_available",
    "atomate2_memory_add",
    "atomate2_memory_search",
    "atomate2_get_info",
]

if _ATOMATE2_AVAILABLE:
    _logger.info("atomate2 integration loaded")
else:
    _logger.debug("atomate2 not available - no-op bridge")
