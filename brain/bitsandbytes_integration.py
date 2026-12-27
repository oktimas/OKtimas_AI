"""bitsandbytes integration for OKTIMAS.

bitsandbytes (MIT) [B185] — optional Python package bridge with OKTIMAS memory.
https://github.com/bitsandbytes-foundation/bitsandbytes

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BITSANDBYTES_AVAILABLE = False
_BITSANDBYTES_IMPORT_ERROR = None
try:
    import bitsandbytes  # type: ignore
    _BITSANDBYTES_AVAILABLE = True
    _BITSANDBYTES_IMPORT_ERROR = None
except Exception as exc:
    _BITSANDBYTES_AVAILABLE = False
    _BITSANDBYTES_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.bitsandbytes")
_ENV_REQUIRED = ()


def is_bitsandbytes_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BITSANDBYTES_AVAILABLE


def bitsandbytes_memory_add(text: str, namespace: str = "bitsandbytes") -> str:
    """Store a note in the OKTIMAS memory layer under the bitsandbytes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bitsandbytes_memory_search(query: str, namespace: str = "bitsandbytes", k: int = 3) -> list:
    """Search OKTIMAS memory for bitsandbytes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bitsandbytes_get_info() -> dict:
    """Return bitsandbytes integration info for discovery/registry."""
    info = {
        "name": "bitsandbytes",
        "repo": "https://github.com/bitsandbytes-foundation/bitsandbytes",
        "license": "MIT",
        "package": "bitsandbytes",
        "available": _BITSANDBYTES_AVAILABLE,
        "load_error": _BITSANDBYTES_IMPORT_ERROR,
        "capabilities": [
            "is_bitsandbytes_available",
            "bitsandbytes_memory_add",
            "bitsandbytes_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_bitsandbytes_available",
    "bitsandbytes_memory_add",
    "bitsandbytes_memory_search",
    "bitsandbytes_get_info",
]

if _BITSANDBYTES_AVAILABLE:
    _logger.info("bitsandbytes integration loaded")
else:
    _logger.debug("bitsandbytes not available - no-op bridge")
