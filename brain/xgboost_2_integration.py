"""XGBoost integration for OKTIMAS.

XGBoost (unverified) [1161] — optional Python package bridge with OKTIMAS memory.
https://github.com/dmlc/xgboost

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_XGBOOST_2_AVAILABLE = False
_XGBOOST_2_IMPORT_ERROR = None
try:
    import xgboost  # type: ignore
    _XGBOOST_2_AVAILABLE = True
    _XGBOOST_2_IMPORT_ERROR = None
except BaseException as exc:
    _XGBOOST_2_AVAILABLE = False
    _XGBOOST_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.xgboost_2")
_ENV_REQUIRED = ()


def is_xgboost_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _XGBOOST_2_AVAILABLE


def xgboost_2_memory_add(text: str, namespace: str = "xgboost_2") -> str:
    """Store a note in the OKTIMAS memory layer under the XGBoost namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xgboost_2_memory_search(query: str, namespace: str = "xgboost_2", k: int = 3) -> list:
    """Search OKTIMAS memory for XGBoost notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xgboost_2_get_info() -> dict:
    """Return XGBoost integration info for discovery/registry."""
    info = {
        "name": "XGBoost",
        "repo": "https://github.com/dmlc/xgboost",
        "license": "unverified",
        "package": "xgboost",
        "available": _XGBOOST_2_AVAILABLE,
        "load_error": _XGBOOST_2_IMPORT_ERROR,
        "capabilities": [
            "is_xgboost_2_available",
            "xgboost_2_memory_add",
            "xgboost_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_xgboost_2_available",
    "xgboost_2_memory_add",
    "xgboost_2_memory_search",
    "xgboost_2_get_info",
]

if _XGBOOST_2_AVAILABLE:
    _logger.info("XGBoost integration loaded")
else:
    _logger.debug("XGBoost not available - no-op bridge")
