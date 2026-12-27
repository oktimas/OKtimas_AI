"""Genesis integration for OKTIMAS.

Generative physics engine.
https://github.com/Genesis-Embodied-AI/Genesis

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GENESIS_AVAILABLE = False
_GENESIS_IMPORT_ERROR = None
try:
    import genesis  # type: ignore
    _GENESIS_AVAILABLE = True
    _GENESIS_IMPORT_ERROR = None
except Exception as exc:
    _GENESIS_AVAILABLE = False
    _GENESIS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.genesis")
_ENV_REQUIRED = ()


def is_genesis_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GENESIS_AVAILABLE


def genesis_memory_add(text: str, namespace: str = "genesis") -> str:
    """Store a note in the OKTIMAS memory layer under the Genesis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genesis_memory_search(query: str, namespace: str = "genesis", k: int = 3) -> list:
    """Search OKTIMAS memory for Genesis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genesis_get_info() -> dict:
    """Return Genesis integration info for discovery/registry."""
    info = {
        "name": "Genesis",
        "repo": "https://github.com/Genesis-Embodied-AI/Genesis",
        "license": "Apache-2.0",
        "package": "genesis-world",
        "available": _GENESIS_AVAILABLE,
        "load_error": _GENESIS_IMPORT_ERROR,
        "capabilities": [
            "is_genesis_available",
            "genesis_memory_add",
            "genesis_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_genesis_available",
    "genesis_memory_add",
    "genesis_memory_search",
    "genesis_get_info",
]

if _GENESIS_AVAILABLE:
    _logger.info("Genesis integration loaded")
else:
    _logger.debug("Genesis not available - no-op bridge")
