"""soda-core integration for OKTIMAS.

soda-core (Proprietary) [1568] — optional Python package bridge with OKTIMAS memory.
https://github.com/sodadata/soda-core

License: Proprietary. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SODA_CORE_AVAILABLE = False
_SODA_CORE_IMPORT_ERROR = None
try:
    import soda  # type: ignore
    _SODA_CORE_AVAILABLE = True
    _SODA_CORE_IMPORT_ERROR = None
except BaseException as exc:
    _SODA_CORE_AVAILABLE = False
    _SODA_CORE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.soda_core")
_ENV_REQUIRED = ()


def is_soda_core_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SODA_CORE_AVAILABLE


def soda_core_memory_add(text: str, namespace: str = "soda_core") -> str:
    """Store a note in the OKTIMAS memory layer under the soda-core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def soda_core_memory_search(query: str, namespace: str = "soda_core", k: int = 3) -> list:
    """Search OKTIMAS memory for soda-core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def soda_core_get_info() -> dict:
    """Return soda-core integration info for discovery/registry."""
    info = {
        "name": "soda-core",
        "repo": "https://github.com/sodadata/soda-core",
        "license": "Proprietary",
        "package": "soda-core",
        "available": _SODA_CORE_AVAILABLE,
        "load_error": _SODA_CORE_IMPORT_ERROR,
        "capabilities": [
            "is_soda_core_available",
            "soda_core_memory_add",
            "soda_core_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_soda_core_available",
    "soda_core_memory_add",
    "soda_core_memory_search",
    "soda_core_get_info",
]

if _SODA_CORE_AVAILABLE:
    _logger.info("soda-core integration loaded")
else:
    _logger.debug("soda-core not available - no-op bridge")
