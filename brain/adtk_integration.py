"""adtk integration for OKTIMAS.

adtk (Mozilla Public License 2.0 (MPL 2.0)) [1562] — optional Python package bridge with OKTIMAS memory.
https://github.com/arundo/adtk

License: Mozilla Public License 2.0 (MPL 2.0). Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ADTK_AVAILABLE = False
_ADTK_IMPORT_ERROR = None
try:
    import adtk  # type: ignore
    _ADTK_AVAILABLE = True
    _ADTK_IMPORT_ERROR = None
except BaseException as exc:
    _ADTK_AVAILABLE = False
    _ADTK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.adtk")
_ENV_REQUIRED = ()


def is_adtk_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ADTK_AVAILABLE


def adtk_memory_add(text: str, namespace: str = "adtk") -> str:
    """Store a note in the OKTIMAS memory layer under the adtk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adtk_memory_search(query: str, namespace: str = "adtk", k: int = 3) -> list:
    """Search OKTIMAS memory for adtk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adtk_get_info() -> dict:
    """Return adtk integration info for discovery/registry."""
    info = {
        "name": "adtk",
        "repo": "https://github.com/arundo/adtk",
        "license": "Mozilla Public License 2.0 (MPL 2.0)",
        "package": "adtk",
        "available": _ADTK_AVAILABLE,
        "load_error": _ADTK_IMPORT_ERROR,
        "capabilities": [
            "is_adtk_available",
            "adtk_memory_add",
            "adtk_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_adtk_available",
    "adtk_memory_add",
    "adtk_memory_search",
    "adtk_get_info",
]

if _ADTK_AVAILABLE:
    _logger.info("adtk integration loaded")
else:
    _logger.debug("adtk not available - no-op bridge")
