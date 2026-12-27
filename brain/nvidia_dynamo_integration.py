"""NVIDIA Dynamo integration for OKTIMAS.

NVIDIA Dynamo (Apache-2.0) [350] — optional Python package bridge with OKTIMAS memory.
https://github.com/ai-dynamo/dynamo

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NVIDIA_DYNAMO_AVAILABLE = False
_NVIDIA_DYNAMO_IMPORT_ERROR = None
try:
    import nvidia_dynamo  # type: ignore
    _NVIDIA_DYNAMO_AVAILABLE = True
    _NVIDIA_DYNAMO_IMPORT_ERROR = None
except BaseException as exc:
    _NVIDIA_DYNAMO_AVAILABLE = False
    _NVIDIA_DYNAMO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nvidia_dynamo")
_ENV_REQUIRED = ('NVIDIA_DYNAMO_URL',)


def is_nvidia_dynamo_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NVIDIA_DYNAMO_AVAILABLE


def nvidia_dynamo_memory_add(text: str, namespace: str = "nvidia_dynamo") -> str:
    """Store a note in the OKTIMAS memory layer under the NVIDIA Dynamo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvidia_dynamo_memory_search(query: str, namespace: str = "nvidia_dynamo", k: int = 3) -> list:
    """Search OKTIMAS memory for NVIDIA Dynamo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvidia_dynamo_get_info() -> dict:
    """Return NVIDIA Dynamo integration info for discovery/registry."""
    info = {
        "name": "NVIDIA Dynamo",
        "repo": "https://github.com/ai-dynamo/dynamo",
        "license": "Apache-2.0",
        "package": "nvidia-dynamo",
        "available": _NVIDIA_DYNAMO_AVAILABLE,
        "load_error": _NVIDIA_DYNAMO_IMPORT_ERROR,
        "capabilities": [
            "is_nvidia_dynamo_available",
            "nvidia_dynamo_memory_add",
            "nvidia_dynamo_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nvidia_dynamo_available",
    "nvidia_dynamo_memory_add",
    "nvidia_dynamo_memory_search",
    "nvidia_dynamo_get_info",
]

if _NVIDIA_DYNAMO_AVAILABLE:
    _logger.info("NVIDIA Dynamo integration loaded")
else:
    _logger.debug("NVIDIA Dynamo not available - no-op bridge")
