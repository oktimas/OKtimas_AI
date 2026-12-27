"""Lag-Llama integration for OKTIMAS.

Lag-Llama (unverified) [369] — optional Python package bridge with OKTIMAS memory.
https://github.com/time-series-foundation-models/lag-llama

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LAG_LLAMA_AVAILABLE = False
_LAG_LLAMA_IMPORT_ERROR = None
try:
    import lag_llama  # type: ignore
    _LAG_LLAMA_AVAILABLE = True
    _LAG_LLAMA_IMPORT_ERROR = None
except BaseException as exc:
    _LAG_LLAMA_AVAILABLE = False
    _LAG_LLAMA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lag_llama")
_ENV_REQUIRED = ()


def is_lag_llama_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LAG_LLAMA_AVAILABLE


def lag_llama_memory_add(text: str, namespace: str = "lag_llama") -> str:
    """Store a note in the OKTIMAS memory layer under the Lag-Llama namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lag_llama_memory_search(query: str, namespace: str = "lag_llama", k: int = 3) -> list:
    """Search OKTIMAS memory for Lag-Llama notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lag_llama_get_info() -> dict:
    """Return Lag-Llama integration info for discovery/registry."""
    info = {
        "name": "Lag-Llama",
        "repo": "https://github.com/time-series-foundation-models/lag-llama",
        "license": "unverified",
        "package": "lag-llama",
        "available": _LAG_LLAMA_AVAILABLE,
        "load_error": _LAG_LLAMA_IMPORT_ERROR,
        "capabilities": [
            "is_lag_llama_available",
            "lag_llama_memory_add",
            "lag_llama_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lag_llama_available",
    "lag_llama_memory_add",
    "lag_llama_memory_search",
    "lag_llama_get_info",
]

if _LAG_LLAMA_AVAILABLE:
    _logger.info("Lag-Llama integration loaded")
else:
    _logger.debug("Lag-Llama not available - no-op bridge")
