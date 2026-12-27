"""ultracontext integration for OKTIMAS.

ultracontext (Apache-2.0) [154] — optional Python package bridge with OKTIMAS memory.
https://github.com/ultracontext/ultracontext

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ULTRACONTEXT_AVAILABLE = False
_ULTRACONTEXT_IMPORT_ERROR = None
try:
    import ultracontext  # type: ignore
    _ULTRACONTEXT_AVAILABLE = True
    _ULTRACONTEXT_IMPORT_ERROR = None
except BaseException as exc:
    _ULTRACONTEXT_AVAILABLE = False
    _ULTRACONTEXT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ultracontext")
_ENV_REQUIRED = ('ULTRACONTEXT_URL',)


def is_ultracontext_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ULTRACONTEXT_AVAILABLE


def ultracontext_memory_add(text: str, namespace: str = "ultracontext") -> str:
    """Store a note in the OKTIMAS memory layer under the ultracontext namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ultracontext_memory_search(query: str, namespace: str = "ultracontext", k: int = 3) -> list:
    """Search OKTIMAS memory for ultracontext notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ultracontext_get_info() -> dict:
    """Return ultracontext integration info for discovery/registry."""
    info = {
        "name": "ultracontext",
        "repo": "https://github.com/ultracontext/ultracontext",
        "license": "Apache-2.0",
        "package": "ultracontext",
        "available": _ULTRACONTEXT_AVAILABLE,
        "load_error": _ULTRACONTEXT_IMPORT_ERROR,
        "capabilities": [
            "is_ultracontext_available",
            "ultracontext_memory_add",
            "ultracontext_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ultracontext_available",
    "ultracontext_memory_add",
    "ultracontext_memory_search",
    "ultracontext_get_info",
]

if _ULTRACONTEXT_AVAILABLE:
    _logger.info("ultracontext integration loaded")
else:
    _logger.debug("ultracontext not available - no-op bridge")
