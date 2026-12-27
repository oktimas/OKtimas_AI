"""splink integration for OKTIMAS.

splink (unverified) [1603] — optional Python package bridge with OKTIMAS memory.
https://github.com/moj-analytical-services/splink

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SPLINK_AVAILABLE = False
_SPLINK_IMPORT_ERROR = None
try:
    import splink  # type: ignore
    _SPLINK_AVAILABLE = True
    _SPLINK_IMPORT_ERROR = None
except BaseException as exc:
    _SPLINK_AVAILABLE = False
    _SPLINK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.splink")
_ENV_REQUIRED = ()


def is_splink_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SPLINK_AVAILABLE


def splink_memory_add(text: str, namespace: str = "splink") -> str:
    """Store a note in the OKTIMAS memory layer under the splink namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def splink_memory_search(query: str, namespace: str = "splink", k: int = 3) -> list:
    """Search OKTIMAS memory for splink notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def splink_get_info() -> dict:
    """Return splink integration info for discovery/registry."""
    info = {
        "name": "splink",
        "repo": "https://github.com/moj-analytical-services/splink",
        "license": "unverified",
        "package": "splink",
        "available": _SPLINK_AVAILABLE,
        "load_error": _SPLINK_IMPORT_ERROR,
        "capabilities": [
            "is_splink_available",
            "splink_memory_add",
            "splink_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_splink_available",
    "splink_memory_add",
    "splink_memory_search",
    "splink_get_info",
]

if _SPLINK_AVAILABLE:
    _logger.info("splink integration loaded")
else:
    _logger.debug("splink not available - no-op bridge")
