"""dstack integration for OKTIMAS.

dstack (Mozilla Public License 2.0 (MPL 2.0)) [342] — optional Python package bridge with OKTIMAS memory.
https://github.com/dstackai/dstack

License: Mozilla Public License 2.0 (MPL 2.0). Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DSTACK_AVAILABLE = False
_DSTACK_IMPORT_ERROR = None
try:
    import dstack  # type: ignore
    _DSTACK_AVAILABLE = True
    _DSTACK_IMPORT_ERROR = None
except BaseException as exc:
    _DSTACK_AVAILABLE = False
    _DSTACK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dstack")
_ENV_REQUIRED = ('DSTACK_URL',)


def is_dstack_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DSTACK_AVAILABLE


def dstack_memory_add(text: str, namespace: str = "dstack") -> str:
    """Store a note in the OKTIMAS memory layer under the dstack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dstack_memory_search(query: str, namespace: str = "dstack", k: int = 3) -> list:
    """Search OKTIMAS memory for dstack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dstack_get_info() -> dict:
    """Return dstack integration info for discovery/registry."""
    info = {
        "name": "dstack",
        "repo": "https://github.com/dstackai/dstack",
        "license": "Mozilla Public License 2.0 (MPL 2.0)",
        "package": "dstack",
        "available": _DSTACK_AVAILABLE,
        "load_error": _DSTACK_IMPORT_ERROR,
        "capabilities": [
            "is_dstack_available",
            "dstack_memory_add",
            "dstack_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dstack_available",
    "dstack_memory_add",
    "dstack_memory_search",
    "dstack_get_info",
]

if _DSTACK_AVAILABLE:
    _logger.info("dstack integration loaded")
else:
    _logger.debug("dstack not available - no-op bridge")
