"""mcpadapt integration for OKTIMAS.

mcpadapt (MIT) [155] — optional Python package bridge with OKTIMAS memory.
https://github.com/grll/mcpadapt

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MCPADAPT_AVAILABLE = False
_MCPADAPT_IMPORT_ERROR = None
try:
    import mcpadapt  # type: ignore
    _MCPADAPT_AVAILABLE = True
    _MCPADAPT_IMPORT_ERROR = None
except BaseException as exc:
    _MCPADAPT_AVAILABLE = False
    _MCPADAPT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mcpadapt")
_ENV_REQUIRED = ('MCPADAPT_URL',)


def is_mcpadapt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MCPADAPT_AVAILABLE


def mcpadapt_memory_add(text: str, namespace: str = "mcpadapt") -> str:
    """Store a note in the OKTIMAS memory layer under the mcpadapt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mcpadapt_memory_search(query: str, namespace: str = "mcpadapt", k: int = 3) -> list:
    """Search OKTIMAS memory for mcpadapt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mcpadapt_get_info() -> dict:
    """Return mcpadapt integration info for discovery/registry."""
    info = {
        "name": "mcpadapt",
        "repo": "https://github.com/grll/mcpadapt",
        "license": "MIT",
        "package": "mcpadapt",
        "available": _MCPADAPT_AVAILABLE,
        "load_error": _MCPADAPT_IMPORT_ERROR,
        "capabilities": [
            "is_mcpadapt_available",
            "mcpadapt_memory_add",
            "mcpadapt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mcpadapt_available",
    "mcpadapt_memory_add",
    "mcpadapt_memory_search",
    "mcpadapt_get_info",
]

if _MCPADAPT_AVAILABLE:
    _logger.info("mcpadapt integration loaded")
else:
    _logger.debug("mcpadapt not available - no-op bridge")
