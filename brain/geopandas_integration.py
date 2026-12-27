"""GeoPandas integration for OKTIMAS.

GeoPandas (unverified) [782] — optional Python package bridge with OKTIMAS memory.
https://github.com/geopandas/geopandas

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GEOPANDAS_AVAILABLE = False
_GEOPANDAS_IMPORT_ERROR = None
try:
    import geopandas  # type: ignore
    _GEOPANDAS_AVAILABLE = True
    _GEOPANDAS_IMPORT_ERROR = None
except BaseException as exc:
    _GEOPANDAS_AVAILABLE = False
    _GEOPANDAS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.geopandas")
_ENV_REQUIRED = ()


def is_geopandas_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GEOPANDAS_AVAILABLE


def geopandas_memory_add(text: str, namespace: str = "geopandas") -> str:
    """Store a note in the OKTIMAS memory layer under the GeoPandas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def geopandas_memory_search(query: str, namespace: str = "geopandas", k: int = 3) -> list:
    """Search OKTIMAS memory for GeoPandas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def geopandas_get_info() -> dict:
    """Return GeoPandas integration info for discovery/registry."""
    info = {
        "name": "GeoPandas",
        "repo": "https://github.com/geopandas/geopandas",
        "license": "unverified",
        "package": "geopandas",
        "available": _GEOPANDAS_AVAILABLE,
        "load_error": _GEOPANDAS_IMPORT_ERROR,
        "capabilities": [
            "is_geopandas_available",
            "geopandas_memory_add",
            "geopandas_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_geopandas_available",
    "geopandas_memory_add",
    "geopandas_memory_search",
    "geopandas_get_info",
]

if _GEOPANDAS_AVAILABLE:
    _logger.info("GeoPandas integration loaded")
else:
    _logger.debug("GeoPandas not available - no-op bridge")
