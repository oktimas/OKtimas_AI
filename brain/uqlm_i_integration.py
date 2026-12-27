"""uqlm integration for OKTIMAS.

uqlm (Apache-2.0) [60] — optional Python package bridge with OKTIMAS memory.
https://github.com/cvs-health/uqlm

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UQLM_I_AVAILABLE = False
_UQLM_I_IMPORT_ERROR = None
try:
    import uqlm  # type: ignore
    _UQLM_I_AVAILABLE = True
    _UQLM_I_IMPORT_ERROR = None
except BaseException as exc:
    _UQLM_I_AVAILABLE = False
    _UQLM_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.uqlm_i")
_ENV_REQUIRED = ('UQLM_I_URL',)


def is_uqlm_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UQLM_I_AVAILABLE


def uqlm_i_memory_add(text: str, namespace: str = "uqlm_i") -> str:
    """Store a note in the OKTIMAS memory layer under the uqlm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uqlm_i_memory_search(query: str, namespace: str = "uqlm_i", k: int = 3) -> list:
    """Search OKTIMAS memory for uqlm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uqlm_i_get_info() -> dict:
    """Return uqlm integration info for discovery/registry."""
    info = {
        "name": "uqlm",
        "repo": "https://github.com/cvs-health/uqlm",
        "license": "Apache-2.0",
        "package": "uqlm",
        "available": _UQLM_I_AVAILABLE,
        "load_error": _UQLM_I_IMPORT_ERROR,
        "capabilities": [
            "is_uqlm_i_available",
            "uqlm_i_memory_add",
            "uqlm_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_uqlm_i_available",
    "uqlm_i_memory_add",
    "uqlm_i_memory_search",
    "uqlm_i_get_info",
]

if _UQLM_I_AVAILABLE:
    _logger.info("uqlm integration loaded")
else:
    _logger.debug("uqlm not available - no-op bridge")
