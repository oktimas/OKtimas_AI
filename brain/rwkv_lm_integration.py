"""RWKV-LM integration for OKTIMAS.

RWKV-LM (Apache-2.0) [B158] — optional Python package bridge with OKTIMAS memory.
https://github.com/BlinkDL/RWKV-LM

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RWKV_LM_AVAILABLE = False
_RWKV_LM_IMPORT_ERROR = None
try:
    import rwkv  # type: ignore
    _RWKV_LM_AVAILABLE = True
    _RWKV_LM_IMPORT_ERROR = None
except Exception as exc:
    _RWKV_LM_AVAILABLE = False
    _RWKV_LM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.rwkv_lm")
_ENV_REQUIRED = ()


def is_rwkv_lm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RWKV_LM_AVAILABLE


def rwkv_lm_memory_add(text: str, namespace: str = "rwkv_lm") -> str:
    """Store a note in the OKTIMAS memory layer under the RWKV-LM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rwkv_lm_memory_search(query: str, namespace: str = "rwkv_lm", k: int = 3) -> list:
    """Search OKTIMAS memory for RWKV-LM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rwkv_lm_get_info() -> dict:
    """Return RWKV-LM integration info for discovery/registry."""
    info = {
        "name": "RWKV-LM",
        "repo": "https://github.com/BlinkDL/RWKV-LM",
        "license": "Apache-2.0",
        "package": "rwkv",
        "available": _RWKV_LM_AVAILABLE,
        "load_error": _RWKV_LM_IMPORT_ERROR,
        "capabilities": [
            "is_rwkv_lm_available",
            "rwkv_lm_memory_add",
            "rwkv_lm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_rwkv_lm_available",
    "rwkv_lm_memory_add",
    "rwkv_lm_memory_search",
    "rwkv_lm_get_info",
]

if _RWKV_LM_AVAILABLE:
    _logger.info("RWKV-LM integration loaded")
else:
    _logger.debug("RWKV-LM not available - no-op bridge")
