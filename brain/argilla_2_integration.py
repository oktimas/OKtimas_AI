"""argilla integration for OKTIMAS.

argilla (Apache 2.0) [1510] — optional Python package bridge with OKTIMAS memory.
https://github.com/argilla-io/argilla

License: Apache 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ARGILLA_2_AVAILABLE = False
_ARGILLA_2_IMPORT_ERROR = None
try:
    import argilla  # type: ignore
    _ARGILLA_2_AVAILABLE = True
    _ARGILLA_2_IMPORT_ERROR = None
except BaseException as exc:
    _ARGILLA_2_AVAILABLE = False
    _ARGILLA_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.argilla_2")
_ENV_REQUIRED = ()


def is_argilla_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ARGILLA_2_AVAILABLE


def argilla_2_memory_add(text: str, namespace: str = "argilla_2") -> str:
    """Store a note in the OKTIMAS memory layer under the argilla namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def argilla_2_memory_search(query: str, namespace: str = "argilla_2", k: int = 3) -> list:
    """Search OKTIMAS memory for argilla notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def argilla_2_get_info() -> dict:
    """Return argilla integration info for discovery/registry."""
    info = {
        "name": "argilla",
        "repo": "https://github.com/argilla-io/argilla",
        "license": "Apache 2.0",
        "package": "argilla",
        "available": _ARGILLA_2_AVAILABLE,
        "load_error": _ARGILLA_2_IMPORT_ERROR,
        "capabilities": [
            "is_argilla_2_available",
            "argilla_2_memory_add",
            "argilla_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_argilla_2_available",
    "argilla_2_memory_add",
    "argilla_2_memory_search",
    "argilla_2_get_info",
]

if _ARGILLA_2_AVAILABLE:
    _logger.info("argilla integration loaded")
else:
    _logger.debug("argilla not available - no-op bridge")
