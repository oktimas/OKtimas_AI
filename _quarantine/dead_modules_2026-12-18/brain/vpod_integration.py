"""vpod integration for OKTIMAS.

vpod (Apache-2.0) [54] — optional Python package bridge with OKTIMAS memory.
https://github.com/capsulerun/vpod

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VPOD_AVAILABLE = False
_VPOD_IMPORT_ERROR = None
try:
    import vpod  # type: ignore
    _VPOD_AVAILABLE = True
    _VPOD_IMPORT_ERROR = None
except BaseException as exc:
    _VPOD_AVAILABLE = False
    _VPOD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vpod")
_ENV_REQUIRED = ('VPOD_URL',)


def is_vpod_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VPOD_AVAILABLE


def vpod_memory_add(text: str, namespace: str = "vpod") -> str:
    """Store a note in the OKTIMAS memory layer under the vpod namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vpod_memory_search(query: str, namespace: str = "vpod", k: int = 3) -> list:
    """Search OKTIMAS memory for vpod notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vpod_get_info() -> dict:
    """Return vpod integration info for discovery/registry."""
    info = {
        "name": "vpod",
        "repo": "https://github.com/capsulerun/vpod",
        "license": "Apache-2.0",
        "package": "vpod",
        "available": _VPOD_AVAILABLE,
        "load_error": _VPOD_IMPORT_ERROR,
        "capabilities": [
            "is_vpod_available",
            "vpod_memory_add",
            "vpod_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vpod_available",
    "vpod_memory_add",
    "vpod_memory_search",
    "vpod_get_info",
]

if _VPOD_AVAILABLE:
    _logger.info("vpod integration loaded")
else:
    _logger.debug("vpod not available - no-op bridge")
