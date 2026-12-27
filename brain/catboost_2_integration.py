"""CatBoost integration for OKTIMAS.

CatBoost (Apache License, Version 2.0) [1166] — optional Python package bridge with OKTIMAS memory.
https://github.com/catboost/catboost

License: Apache License, Version 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CATBOOST_2_AVAILABLE = False
_CATBOOST_2_IMPORT_ERROR = None
try:
    import catboost  # type: ignore
    _CATBOOST_2_AVAILABLE = True
    _CATBOOST_2_IMPORT_ERROR = None
except BaseException as exc:
    _CATBOOST_2_AVAILABLE = False
    _CATBOOST_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.catboost_2")
_ENV_REQUIRED = ()


def is_catboost_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CATBOOST_2_AVAILABLE


def catboost_2_memory_add(text: str, namespace: str = "catboost_2") -> str:
    """Store a note in the OKTIMAS memory layer under the CatBoost namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def catboost_2_memory_search(query: str, namespace: str = "catboost_2", k: int = 3) -> list:
    """Search OKTIMAS memory for CatBoost notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def catboost_2_get_info() -> dict:
    """Return CatBoost integration info for discovery/registry."""
    info = {
        "name": "CatBoost",
        "repo": "https://github.com/catboost/catboost",
        "license": "Apache License, Version 2.0",
        "package": "catboost",
        "available": _CATBOOST_2_AVAILABLE,
        "load_error": _CATBOOST_2_IMPORT_ERROR,
        "capabilities": [
            "is_catboost_2_available",
            "catboost_2_memory_add",
            "catboost_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_catboost_2_available",
    "catboost_2_memory_add",
    "catboost_2_memory_search",
    "catboost_2_get_info",
]

if _CATBOOST_2_AVAILABLE:
    _logger.info("CatBoost integration loaded")
else:
    _logger.debug("CatBoost not available - no-op bridge")
