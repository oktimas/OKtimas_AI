"""SHAP integration for OKTIMAS.

SHAP (MIT) [B242] — optional Python package bridge with OKTIMAS memory.
https://github.com/shap/shap

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SHAP_AVAILABLE = False
_SHAP_IMPORT_ERROR = None
try:
    import shap  # type: ignore
    _SHAP_AVAILABLE = True
    _SHAP_IMPORT_ERROR = None
except Exception as exc:
    _SHAP_AVAILABLE = False
    _SHAP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.shap")
_ENV_REQUIRED = ()


def is_shap_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SHAP_AVAILABLE


def shap_memory_add(text: str, namespace: str = "shap") -> str:
    """Store a note in the OKTIMAS memory layer under the SHAP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shap_memory_search(query: str, namespace: str = "shap", k: int = 3) -> list:
    """Search OKTIMAS memory for SHAP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shap_get_info() -> dict:
    """Return SHAP integration info for discovery/registry."""
    info = {
        "name": "SHAP",
        "repo": "https://github.com/shap/shap",
        "license": "MIT",
        "package": "shap",
        "available": _SHAP_AVAILABLE,
        "load_error": _SHAP_IMPORT_ERROR,
        "capabilities": [
            "is_shap_available",
            "shap_memory_add",
            "shap_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_shap_available",
    "shap_memory_add",
    "shap_memory_search",
    "shap_get_info",
]

if _SHAP_AVAILABLE:
    _logger.info("SHAP integration loaded")
else:
    _logger.debug("SHAP not available - no-op bridge")
