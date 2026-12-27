"""empyrical integration for OKTIMAS.

empyrical (Apache License, Version 2.0) [604] — optional Python package bridge with OKTIMAS memory.
https://github.com/quantopian/empyrical

License: Apache License, Version 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EMPYRICAL_AVAILABLE = False
_EMPYRICAL_IMPORT_ERROR = None
try:
    import empyrical  # type: ignore
    _EMPYRICAL_AVAILABLE = True
    _EMPYRICAL_IMPORT_ERROR = None
except BaseException as exc:
    _EMPYRICAL_AVAILABLE = False
    _EMPYRICAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.empyrical")
_ENV_REQUIRED = ()


def is_empyrical_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EMPYRICAL_AVAILABLE


def empyrical_memory_add(text: str, namespace: str = "empyrical") -> str:
    """Store a note in the OKTIMAS memory layer under the empyrical namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def empyrical_memory_search(query: str, namespace: str = "empyrical", k: int = 3) -> list:
    """Search OKTIMAS memory for empyrical notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def empyrical_get_info() -> dict:
    """Return empyrical integration info for discovery/registry."""
    info = {
        "name": "empyrical",
        "repo": "https://github.com/quantopian/empyrical",
        "license": "Apache License, Version 2.0",
        "package": "empyrical",
        "available": _EMPYRICAL_AVAILABLE,
        "load_error": _EMPYRICAL_IMPORT_ERROR,
        "capabilities": [
            "is_empyrical_available",
            "empyrical_memory_add",
            "empyrical_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_empyrical_available",
    "empyrical_memory_add",
    "empyrical_memory_search",
    "empyrical_get_info",
]

if _EMPYRICAL_AVAILABLE:
    _logger.info("empyrical integration loaded")
else:
    _logger.debug("empyrical not available - no-op bridge")
