"""gptme integration for OKTIMAS.

gptme (MIT) [85] — optional Python package bridge with OKTIMAS memory.
https://github.com/gptme/gptme

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GPTME_AVAILABLE = False
_GPTME_IMPORT_ERROR = None
try:
    import gptme  # type: ignore
    _GPTME_AVAILABLE = True
    _GPTME_IMPORT_ERROR = None
except BaseException as exc:
    _GPTME_AVAILABLE = False
    _GPTME_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gptme")
_ENV_REQUIRED = ('GPTME_URL',)


def is_gptme_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GPTME_AVAILABLE


def gptme_memory_add(text: str, namespace: str = "gptme") -> str:
    """Store a note in the OKTIMAS memory layer under the gptme namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gptme_memory_search(query: str, namespace: str = "gptme", k: int = 3) -> list:
    """Search OKTIMAS memory for gptme notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gptme_get_info() -> dict:
    """Return gptme integration info for discovery/registry."""
    info = {
        "name": "gptme",
        "repo": "https://github.com/gptme/gptme",
        "license": "MIT",
        "package": "gptme",
        "available": _GPTME_AVAILABLE,
        "load_error": _GPTME_IMPORT_ERROR,
        "capabilities": [
            "is_gptme_available",
            "gptme_memory_add",
            "gptme_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gptme_available",
    "gptme_memory_add",
    "gptme_memory_search",
    "gptme_get_info",
]

if _GPTME_AVAILABLE:
    _logger.info("gptme integration loaded")
else:
    _logger.debug("gptme not available - no-op bridge")
