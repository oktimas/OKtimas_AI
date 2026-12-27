"""pezzo integration for OKTIMAS.

pezzo (Apache-2.0) [60] — optional Python package bridge with OKTIMAS memory.
https://github.com/pezzolabs/pezzo

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PEZZO_AVAILABLE = False
_PEZZO_IMPORT_ERROR = None
try:
    import pezzo  # type: ignore
    _PEZZO_AVAILABLE = True
    _PEZZO_IMPORT_ERROR = None
except BaseException as exc:
    _PEZZO_AVAILABLE = False
    _PEZZO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pezzo")
_ENV_REQUIRED = ('PEZZO_URL',)


def is_pezzo_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PEZZO_AVAILABLE


def pezzo_memory_add(text: str, namespace: str = "pezzo") -> str:
    """Store a note in the OKTIMAS memory layer under the pezzo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pezzo_memory_search(query: str, namespace: str = "pezzo", k: int = 3) -> list:
    """Search OKTIMAS memory for pezzo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pezzo_get_info() -> dict:
    """Return pezzo integration info for discovery/registry."""
    info = {
        "name": "pezzo",
        "repo": "https://github.com/pezzolabs/pezzo",
        "license": "Apache-2.0",
        "package": "pezzo",
        "available": _PEZZO_AVAILABLE,
        "load_error": _PEZZO_IMPORT_ERROR,
        "capabilities": [
            "is_pezzo_available",
            "pezzo_memory_add",
            "pezzo_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pezzo_available",
    "pezzo_memory_add",
    "pezzo_memory_search",
    "pezzo_get_info",
]

if _PEZZO_AVAILABLE:
    _logger.info("pezzo integration loaded")
else:
    _logger.debug("pezzo not available - no-op bridge")
