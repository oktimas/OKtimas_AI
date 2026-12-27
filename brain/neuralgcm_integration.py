"""NeuralGCM integration for OKTIMAS.

NeuralGCM (unverified) [843] — optional Python package bridge with OKTIMAS memory.
https://github.com/neuralgcm/neuralgcm

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NEURALGCM_AVAILABLE = False
_NEURALGCM_IMPORT_ERROR = None
try:
    import neuralgcm  # type: ignore
    _NEURALGCM_AVAILABLE = True
    _NEURALGCM_IMPORT_ERROR = None
except BaseException as exc:
    _NEURALGCM_AVAILABLE = False
    _NEURALGCM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.neuralgcm")
_ENV_REQUIRED = ()


def is_neuralgcm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NEURALGCM_AVAILABLE


def neuralgcm_memory_add(text: str, namespace: str = "neuralgcm") -> str:
    """Store a note in the OKTIMAS memory layer under the NeuralGCM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neuralgcm_memory_search(query: str, namespace: str = "neuralgcm", k: int = 3) -> list:
    """Search OKTIMAS memory for NeuralGCM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neuralgcm_get_info() -> dict:
    """Return NeuralGCM integration info for discovery/registry."""
    info = {
        "name": "NeuralGCM",
        "repo": "https://github.com/neuralgcm/neuralgcm",
        "license": "unverified",
        "package": "neuralgcm",
        "available": _NEURALGCM_AVAILABLE,
        "load_error": _NEURALGCM_IMPORT_ERROR,
        "capabilities": [
            "is_neuralgcm_available",
            "neuralgcm_memory_add",
            "neuralgcm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_neuralgcm_available",
    "neuralgcm_memory_add",
    "neuralgcm_memory_search",
    "neuralgcm_get_info",
]

if _NEURALGCM_AVAILABLE:
    _logger.info("NeuralGCM integration loaded")
else:
    _logger.debug("NeuralGCM not available - no-op bridge")
