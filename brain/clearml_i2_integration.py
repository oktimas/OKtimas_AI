"""clearml integration for OKTIMAS.

clearml (Apache-2.0) [69] — optional Python package bridge with OKTIMAS memory.
https://github.com/clearml/clearml

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CLEARML_I2_AVAILABLE = False
_CLEARML_I2_IMPORT_ERROR = None
try:
    import clearml  # type: ignore
    _CLEARML_I2_AVAILABLE = True
    _CLEARML_I2_IMPORT_ERROR = None
except BaseException as exc:
    _CLEARML_I2_AVAILABLE = False
    _CLEARML_I2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.clearml_i2")
_ENV_REQUIRED = ('CLEARML_I2_URL',)


def is_clearml_i2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CLEARML_I2_AVAILABLE


def clearml_i2_memory_add(text: str, namespace: str = "clearml_i2") -> str:
    """Store a note in the OKTIMAS memory layer under the clearml namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def clearml_i2_memory_search(query: str, namespace: str = "clearml_i2", k: int = 3) -> list:
    """Search OKTIMAS memory for clearml notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def clearml_i2_get_info() -> dict:
    """Return clearml integration info for discovery/registry."""
    info = {
        "name": "clearml",
        "repo": "https://github.com/clearml/clearml",
        "license": "Apache-2.0",
        "package": "clearml",
        "available": _CLEARML_I2_AVAILABLE,
        "load_error": _CLEARML_I2_IMPORT_ERROR,
        "capabilities": [
            "is_clearml_i2_available",
            "clearml_i2_memory_add",
            "clearml_i2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_clearml_i2_available",
    "clearml_i2_memory_add",
    "clearml_i2_memory_search",
    "clearml_i2_get_info",
]

if _CLEARML_I2_AVAILABLE:
    _logger.info("clearml integration loaded")
else:
    _logger.debug("clearml not available - no-op bridge")
