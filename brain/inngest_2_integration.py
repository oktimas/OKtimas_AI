"""inngest integration for OKTIMAS.

inngest (unverified) [1443] — optional Python package bridge with OKTIMAS memory.
https://github.com/inngest/inngest

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INNGEST_2_AVAILABLE = False
_INNGEST_2_IMPORT_ERROR = None
try:
    import inngest  # type: ignore
    _INNGEST_2_AVAILABLE = True
    _INNGEST_2_IMPORT_ERROR = None
except BaseException as exc:
    _INNGEST_2_AVAILABLE = False
    _INNGEST_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.inngest_2")
_ENV_REQUIRED = ()


def is_inngest_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INNGEST_2_AVAILABLE


def inngest_2_memory_add(text: str, namespace: str = "inngest_2") -> str:
    """Store a note in the OKTIMAS memory layer under the inngest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inngest_2_memory_search(query: str, namespace: str = "inngest_2", k: int = 3) -> list:
    """Search OKTIMAS memory for inngest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inngest_2_get_info() -> dict:
    """Return inngest integration info for discovery/registry."""
    info = {
        "name": "inngest",
        "repo": "https://github.com/inngest/inngest",
        "license": "unverified",
        "package": "inngest",
        "available": _INNGEST_2_AVAILABLE,
        "load_error": _INNGEST_2_IMPORT_ERROR,
        "capabilities": [
            "is_inngest_2_available",
            "inngest_2_memory_add",
            "inngest_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_inngest_2_available",
    "inngest_2_memory_add",
    "inngest_2_memory_search",
    "inngest_2_get_info",
]

if _INNGEST_2_AVAILABLE:
    _logger.info("inngest integration loaded")
else:
    _logger.debug("inngest not available - no-op bridge")
