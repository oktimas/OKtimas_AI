"""H2O-3 integration for OKTIMAS.

H2O-3 (Apache-2.0) [B346] — optional Python package bridge with OKTIMAS memory.
https://github.com/h2oai/h2o-3

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_H2O_AVAILABLE = False
_H2O_IMPORT_ERROR = None
try:
    import h2o  # type: ignore
    _H2O_AVAILABLE = True
    _H2O_IMPORT_ERROR = None
except Exception as exc:
    _H2O_AVAILABLE = False
    _H2O_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.h2o")
_ENV_REQUIRED = ()


def is_h2o_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _H2O_AVAILABLE


def h2o_memory_add(text: str, namespace: str = "h2o") -> str:
    """Store a note in the OKTIMAS memory layer under the H2O-3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def h2o_memory_search(query: str, namespace: str = "h2o", k: int = 3) -> list:
    """Search OKTIMAS memory for H2O-3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def h2o_get_info() -> dict:
    """Return H2O-3 integration info for discovery/registry."""
    info = {
        "name": "H2O-3",
        "repo": "https://github.com/h2oai/h2o-3",
        "license": "Apache-2.0",
        "package": "h2o",
        "available": _H2O_AVAILABLE,
        "load_error": _H2O_IMPORT_ERROR,
        "capabilities": [
            "is_h2o_available",
            "h2o_memory_add",
            "h2o_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_h2o_available",
    "h2o_memory_add",
    "h2o_memory_search",
    "h2o_get_info",
]

if _H2O_AVAILABLE:
    _logger.info("H2O-3 integration loaded")
else:
    _logger.debug("H2O-3 not available - no-op bridge")
