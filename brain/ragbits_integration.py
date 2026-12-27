"""ragbits integration for OKTIMAS.

ragbits (MIT) [131] — optional Python package bridge with OKTIMAS memory.
https://github.com/deepsense-ai/ragbits

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RAGBITS_AVAILABLE = False
_RAGBITS_IMPORT_ERROR = None
try:
    import ragbits  # type: ignore
    _RAGBITS_AVAILABLE = True
    _RAGBITS_IMPORT_ERROR = None
except BaseException as exc:
    _RAGBITS_AVAILABLE = False
    _RAGBITS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ragbits")
_ENV_REQUIRED = ('RAGBITS_URL',)


def is_ragbits_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RAGBITS_AVAILABLE


def ragbits_memory_add(text: str, namespace: str = "ragbits") -> str:
    """Store a note in the OKTIMAS memory layer under the ragbits namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragbits_memory_search(query: str, namespace: str = "ragbits", k: int = 3) -> list:
    """Search OKTIMAS memory for ragbits notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ragbits_get_info() -> dict:
    """Return ragbits integration info for discovery/registry."""
    info = {
        "name": "ragbits",
        "repo": "https://github.com/deepsense-ai/ragbits",
        "license": "MIT",
        "package": "ragbits",
        "available": _RAGBITS_AVAILABLE,
        "load_error": _RAGBITS_IMPORT_ERROR,
        "capabilities": [
            "is_ragbits_available",
            "ragbits_memory_add",
            "ragbits_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ragbits_available",
    "ragbits_memory_add",
    "ragbits_memory_search",
    "ragbits_get_info",
]

if _RAGBITS_AVAILABLE:
    _logger.info("ragbits integration loaded")
else:
    _logger.debug("ragbits not available - no-op bridge")
