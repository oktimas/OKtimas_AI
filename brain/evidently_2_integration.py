"""evidently integration for OKTIMAS.

evidently (Apache License 2.0) [1569] — optional Python package bridge with OKTIMAS memory.
https://github.com/evidentlyai/evidently

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EVIDENTLY_2_AVAILABLE = False
_EVIDENTLY_2_IMPORT_ERROR = None
try:
    import evidently  # type: ignore
    _EVIDENTLY_2_AVAILABLE = True
    _EVIDENTLY_2_IMPORT_ERROR = None
except BaseException as exc:
    _EVIDENTLY_2_AVAILABLE = False
    _EVIDENTLY_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.evidently_2")
_ENV_REQUIRED = ()


def is_evidently_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EVIDENTLY_2_AVAILABLE


def evidently_2_memory_add(text: str, namespace: str = "evidently_2") -> str:
    """Store a note in the OKTIMAS memory layer under the evidently namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evidently_2_memory_search(query: str, namespace: str = "evidently_2", k: int = 3) -> list:
    """Search OKTIMAS memory for evidently notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evidently_2_get_info() -> dict:
    """Return evidently integration info for discovery/registry."""
    info = {
        "name": "evidently",
        "repo": "https://github.com/evidentlyai/evidently",
        "license": "Apache License 2.0",
        "package": "evidently",
        "available": _EVIDENTLY_2_AVAILABLE,
        "load_error": _EVIDENTLY_2_IMPORT_ERROR,
        "capabilities": [
            "is_evidently_2_available",
            "evidently_2_memory_add",
            "evidently_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_evidently_2_available",
    "evidently_2_memory_add",
    "evidently_2_memory_search",
    "evidently_2_get_info",
]

if _EVIDENTLY_2_AVAILABLE:
    _logger.info("evidently integration loaded")
else:
    _logger.debug("evidently not available - no-op bridge")
