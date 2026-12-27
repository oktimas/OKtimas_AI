"""e2nIEE/pandapower integration for OKTIMAS.

e2nIEE/pandapower (BSD License) [1260] — optional Python package bridge with OKTIMAS memory.
https://github.com/e2nIEE/pandapower

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PANDAPOWER_2_AVAILABLE = False
_PANDAPOWER_2_IMPORT_ERROR = None
try:
    import pandapower  # type: ignore
    _PANDAPOWER_2_AVAILABLE = True
    _PANDAPOWER_2_IMPORT_ERROR = None
except BaseException as exc:
    _PANDAPOWER_2_AVAILABLE = False
    _PANDAPOWER_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pandapower_2")
_ENV_REQUIRED = ()


def is_pandapower_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PANDAPOWER_2_AVAILABLE


def pandapower_2_memory_add(text: str, namespace: str = "pandapower_2") -> str:
    """Store a note in the OKTIMAS memory layer under the e2nIEE/pandapower namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pandapower_2_memory_search(query: str, namespace: str = "pandapower_2", k: int = 3) -> list:
    """Search OKTIMAS memory for e2nIEE/pandapower notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pandapower_2_get_info() -> dict:
    """Return e2nIEE/pandapower integration info for discovery/registry."""
    info = {
        "name": "e2nIEE/pandapower",
        "repo": "https://github.com/e2nIEE/pandapower",
        "license": "BSD License",
        "package": "pandapower",
        "available": _PANDAPOWER_2_AVAILABLE,
        "load_error": _PANDAPOWER_2_IMPORT_ERROR,
        "capabilities": [
            "is_pandapower_2_available",
            "pandapower_2_memory_add",
            "pandapower_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pandapower_2_available",
    "pandapower_2_memory_add",
    "pandapower_2_memory_search",
    "pandapower_2_get_info",
]

if _PANDAPOWER_2_AVAILABLE:
    _logger.info("e2nIEE/pandapower integration loaded")
else:
    _logger.debug("e2nIEE/pandapower not available - no-op bridge")
