"""agentdojo integration for OKTIMAS.

agentdojo (MIT License) [1489] — optional Python package bridge with OKTIMAS memory.
https://github.com/ethz-spylab/agentdojo

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENTDOJO_2_AVAILABLE = False
_AGENTDOJO_2_IMPORT_ERROR = None
try:
    import agentdojo  # type: ignore
    _AGENTDOJO_2_AVAILABLE = True
    _AGENTDOJO_2_IMPORT_ERROR = None
except BaseException as exc:
    _AGENTDOJO_2_AVAILABLE = False
    _AGENTDOJO_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agentdojo_2")
_ENV_REQUIRED = ()


def is_agentdojo_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENTDOJO_2_AVAILABLE


def agentdojo_2_memory_add(text: str, namespace: str = "agentdojo_2") -> str:
    """Store a note in the OKTIMAS memory layer under the agentdojo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentdojo_2_memory_search(query: str, namespace: str = "agentdojo_2", k: int = 3) -> list:
    """Search OKTIMAS memory for agentdojo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentdojo_2_get_info() -> dict:
    """Return agentdojo integration info for discovery/registry."""
    info = {
        "name": "agentdojo",
        "repo": "https://github.com/ethz-spylab/agentdojo",
        "license": "MIT License",
        "package": "agentdojo",
        "available": _AGENTDOJO_2_AVAILABLE,
        "load_error": _AGENTDOJO_2_IMPORT_ERROR,
        "capabilities": [
            "is_agentdojo_2_available",
            "agentdojo_2_memory_add",
            "agentdojo_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agentdojo_2_available",
    "agentdojo_2_memory_add",
    "agentdojo_2_memory_search",
    "agentdojo_2_get_info",
]

if _AGENTDOJO_2_AVAILABLE:
    _logger.info("agentdojo integration loaded")
else:
    _logger.debug("agentdojo not available - no-op bridge")
