"""arcbox integration for OKTIMAS.

arcbox (Apache-2.0) [44] — optional Python package bridge with OKTIMAS memory.
https://github.com/arcboxlabs/arcbox

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ARCBOX_AVAILABLE = False
_ARCBOX_IMPORT_ERROR = None
try:
    import arcbox  # type: ignore
    _ARCBOX_AVAILABLE = True
    _ARCBOX_IMPORT_ERROR = None
except BaseException as exc:
    _ARCBOX_AVAILABLE = False
    _ARCBOX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.arcbox")
_ENV_REQUIRED = ('ARCBOX_URL',)


def is_arcbox_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ARCBOX_AVAILABLE


def arcbox_memory_add(text: str, namespace: str = "arcbox") -> str:
    """Store a note in the OKTIMAS memory layer under the arcbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arcbox_memory_search(query: str, namespace: str = "arcbox", k: int = 3) -> list:
    """Search OKTIMAS memory for arcbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arcbox_get_info() -> dict:
    """Return arcbox integration info for discovery/registry."""
    info = {
        "name": "arcbox",
        "repo": "https://github.com/arcboxlabs/arcbox",
        "license": "Apache-2.0",
        "package": "arcbox",
        "available": _ARCBOX_AVAILABLE,
        "load_error": _ARCBOX_IMPORT_ERROR,
        "capabilities": [
            "is_arcbox_available",
            "arcbox_memory_add",
            "arcbox_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_arcbox_available",
    "arcbox_memory_add",
    "arcbox_memory_search",
    "arcbox_get_info",
]

if _ARCBOX_AVAILABLE:
    _logger.info("arcbox integration loaded")
else:
    _logger.debug("arcbox not available - no-op bridge")
