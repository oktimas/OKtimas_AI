"""torchtune integration for OKTIMAS.

torchtune (BSD-3-Clause) [B177] — optional Python package bridge with OKTIMAS memory.
https://github.com/pytorch/torchtune

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TORCHTUNE_AVAILABLE = False
_TORCHTUNE_IMPORT_ERROR = None
try:
    import torchtune  # type: ignore
    _TORCHTUNE_AVAILABLE = True
    _TORCHTUNE_IMPORT_ERROR = None
except Exception as exc:
    _TORCHTUNE_AVAILABLE = False
    _TORCHTUNE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.torchtune")
_ENV_REQUIRED = ()


def is_torchtune_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TORCHTUNE_AVAILABLE


def torchtune_memory_add(text: str, namespace: str = "torchtune") -> str:
    """Store a note in the OKTIMAS memory layer under the torchtune namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def torchtune_memory_search(query: str, namespace: str = "torchtune", k: int = 3) -> list:
    """Search OKTIMAS memory for torchtune notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def torchtune_get_info() -> dict:
    """Return torchtune integration info for discovery/registry."""
    info = {
        "name": "torchtune",
        "repo": "https://github.com/pytorch/torchtune",
        "license": "BSD-3-Clause",
        "package": "torchtune",
        "available": _TORCHTUNE_AVAILABLE,
        "load_error": _TORCHTUNE_IMPORT_ERROR,
        "capabilities": [
            "is_torchtune_available",
            "torchtune_memory_add",
            "torchtune_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_torchtune_available",
    "torchtune_memory_add",
    "torchtune_memory_search",
    "torchtune_get_info",
]

if _TORCHTUNE_AVAILABLE:
    _logger.info("torchtune integration loaded")
else:
    _logger.debug("torchtune not available - no-op bridge")
