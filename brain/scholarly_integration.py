"""scholarly integration for OKTIMAS.

scholarly (Unlicense) [1039] — optional Python package bridge with OKTIMAS memory.
https://github.com/scholarly-python-package/scholarly

License: Unlicense. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCHOLARLY_AVAILABLE = False
_SCHOLARLY_IMPORT_ERROR = None
try:
    import scholarly  # type: ignore
    _SCHOLARLY_AVAILABLE = True
    _SCHOLARLY_IMPORT_ERROR = None
except BaseException as exc:
    _SCHOLARLY_AVAILABLE = False
    _SCHOLARLY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scholarly")
_ENV_REQUIRED = ()


def is_scholarly_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCHOLARLY_AVAILABLE


def scholarly_memory_add(text: str, namespace: str = "scholarly") -> str:
    """Store a note in the OKTIMAS memory layer under the scholarly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scholarly_memory_search(query: str, namespace: str = "scholarly", k: int = 3) -> list:
    """Search OKTIMAS memory for scholarly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scholarly_get_info() -> dict:
    """Return scholarly integration info for discovery/registry."""
    info = {
        "name": "scholarly",
        "repo": "https://github.com/scholarly-python-package/scholarly",
        "license": "Unlicense",
        "package": "scholarly",
        "available": _SCHOLARLY_AVAILABLE,
        "load_error": _SCHOLARLY_IMPORT_ERROR,
        "capabilities": [
            "is_scholarly_available",
            "scholarly_memory_add",
            "scholarly_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scholarly_available",
    "scholarly_memory_add",
    "scholarly_memory_search",
    "scholarly_get_info",
]

if _SCHOLARLY_AVAILABLE:
    _logger.info("scholarly integration loaded")
else:
    _logger.debug("scholarly not available - no-op bridge")
