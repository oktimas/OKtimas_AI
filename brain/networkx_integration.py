"""NetworkX integration for OKTIMAS.

NetworkX (BSD-3-Clause) [B321] — optional Python package bridge with OKTIMAS memory.
https://github.com/networkx/networkx

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NETWORKX_AVAILABLE = False
_NETWORKX_IMPORT_ERROR = None
try:
    import networkx  # type: ignore
    _NETWORKX_AVAILABLE = True
    _NETWORKX_IMPORT_ERROR = None
except Exception as exc:
    _NETWORKX_AVAILABLE = False
    _NETWORKX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.networkx")
_ENV_REQUIRED = ()


def is_networkx_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NETWORKX_AVAILABLE


def networkx_memory_add(text: str, namespace: str = "networkx") -> str:
    """Store a note in the OKTIMAS memory layer under the NetworkX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def networkx_memory_search(query: str, namespace: str = "networkx", k: int = 3) -> list:
    """Search OKTIMAS memory for NetworkX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def networkx_get_info() -> dict:
    """Return NetworkX integration info for discovery/registry."""
    info = {
        "name": "NetworkX",
        "repo": "https://github.com/networkx/networkx",
        "license": "BSD-3-Clause",
        "package": "networkx",
        "available": _NETWORKX_AVAILABLE,
        "load_error": _NETWORKX_IMPORT_ERROR,
        "capabilities": [
            "is_networkx_available",
            "networkx_memory_add",
            "networkx_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_networkx_available",
    "networkx_memory_add",
    "networkx_memory_search",
    "networkx_get_info",
]

if _NETWORKX_AVAILABLE:
    _logger.info("NetworkX integration loaded")
else:
    _logger.debug("NetworkX not available - no-op bridge")
