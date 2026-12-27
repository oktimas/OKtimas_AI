"""alkove integration for OKTIMAS.

alkove (Apache-2.0) [47] — optional Python package bridge with OKTIMAS memory.
https://github.com/alkove-ai/alkove

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ALKOVE_I_AVAILABLE = False
_ALKOVE_I_IMPORT_ERROR = None
try:
    import alkove  # type: ignore
    _ALKOVE_I_AVAILABLE = True
    _ALKOVE_I_IMPORT_ERROR = None
except BaseException as exc:
    _ALKOVE_I_AVAILABLE = False
    _ALKOVE_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.alkove_i")
_ENV_REQUIRED = ('ALKOVE_I_URL',)


def is_alkove_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ALKOVE_I_AVAILABLE


def alkove_i_memory_add(text: str, namespace: str = "alkove_i") -> str:
    """Store a note in the OKTIMAS memory layer under the alkove namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alkove_i_memory_search(query: str, namespace: str = "alkove_i", k: int = 3) -> list:
    """Search OKTIMAS memory for alkove notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alkove_i_get_info() -> dict:
    """Return alkove integration info for discovery/registry."""
    info = {
        "name": "alkove",
        "repo": "https://github.com/alkove-ai/alkove",
        "license": "Apache-2.0",
        "package": "alkove",
        "available": _ALKOVE_I_AVAILABLE,
        "load_error": _ALKOVE_I_IMPORT_ERROR,
        "capabilities": [
            "is_alkove_i_available",
            "alkove_i_memory_add",
            "alkove_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_alkove_i_available",
    "alkove_i_memory_add",
    "alkove_i_memory_search",
    "alkove_i_get_info",
]

if _ALKOVE_I_AVAILABLE:
    _logger.info("alkove integration loaded")
else:
    _logger.debug("alkove not available - no-op bridge")
