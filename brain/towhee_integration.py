"""towhee integration for OKTIMAS.

towhee (Apache-2.0) [101] — optional Python package bridge with OKTIMAS memory.
https://github.com/towhee-io/towhee

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TOWHEE_AVAILABLE = False
_TOWHEE_IMPORT_ERROR = None
try:
    import towhee  # type: ignore
    _TOWHEE_AVAILABLE = True
    _TOWHEE_IMPORT_ERROR = None
except BaseException as exc:
    _TOWHEE_AVAILABLE = False
    _TOWHEE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.towhee")
_ENV_REQUIRED = ('TOWHEE_URL',)


def is_towhee_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TOWHEE_AVAILABLE


def towhee_memory_add(text: str, namespace: str = "towhee") -> str:
    """Store a note in the OKTIMAS memory layer under the towhee namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def towhee_memory_search(query: str, namespace: str = "towhee", k: int = 3) -> list:
    """Search OKTIMAS memory for towhee notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def towhee_get_info() -> dict:
    """Return towhee integration info for discovery/registry."""
    info = {
        "name": "towhee",
        "repo": "https://github.com/towhee-io/towhee",
        "license": "Apache-2.0",
        "package": "towhee",
        "available": _TOWHEE_AVAILABLE,
        "load_error": _TOWHEE_IMPORT_ERROR,
        "capabilities": [
            "is_towhee_available",
            "towhee_memory_add",
            "towhee_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_towhee_available",
    "towhee_memory_add",
    "towhee_memory_search",
    "towhee_get_info",
]

if _TOWHEE_AVAILABLE:
    _logger.info("towhee integration loaded")
else:
    _logger.debug("towhee not available - no-op bridge")
