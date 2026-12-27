"""Safetensors integration for OKTIMAS.

Safetensors (Apache-2.0) [B184] — optional Python package bridge with OKTIMAS memory.
https://github.com/huggingface/safetensors

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SAFETENSORS_AVAILABLE = False
_SAFETENSORS_IMPORT_ERROR = None
try:
    import safetensors  # type: ignore
    _SAFETENSORS_AVAILABLE = True
    _SAFETENSORS_IMPORT_ERROR = None
except Exception as exc:
    _SAFETENSORS_AVAILABLE = False
    _SAFETENSORS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.safetensors")
_ENV_REQUIRED = ()


def is_safetensors_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SAFETENSORS_AVAILABLE


def safetensors_memory_add(text: str, namespace: str = "safetensors") -> str:
    """Store a note in the OKTIMAS memory layer under the Safetensors namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def safetensors_memory_search(query: str, namespace: str = "safetensors", k: int = 3) -> list:
    """Search OKTIMAS memory for Safetensors notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def safetensors_get_info() -> dict:
    """Return Safetensors integration info for discovery/registry."""
    info = {
        "name": "Safetensors",
        "repo": "https://github.com/huggingface/safetensors",
        "license": "Apache-2.0",
        "package": "safetensors",
        "available": _SAFETENSORS_AVAILABLE,
        "load_error": _SAFETENSORS_IMPORT_ERROR,
        "capabilities": [
            "is_safetensors_available",
            "safetensors_memory_add",
            "safetensors_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_safetensors_available",
    "safetensors_memory_add",
    "safetensors_memory_search",
    "safetensors_get_info",
]

if _SAFETENSORS_AVAILABLE:
    _logger.info("Safetensors integration loaded")
else:
    _logger.debug("Safetensors not available - no-op bridge")
