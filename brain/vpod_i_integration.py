"""vpod integration for OKTIMAS.

vpod (Apache-2.0) [54] — optional Python package bridge with OKTIMAS memory.
https://github.com/capsulerun/vpod

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VPOD_I_AVAILABLE = False
_VPOD_I_IMPORT_ERROR = None
try:
    import vpod  # type: ignore
    _VPOD_I_AVAILABLE = True
    _VPOD_I_IMPORT_ERROR = None
except BaseException as exc:
    _VPOD_I_AVAILABLE = False
    _VPOD_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vpod_i")
_ENV_REQUIRED = ('VPOD_I_URL',)


def is_vpod_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VPOD_I_AVAILABLE


def vpod_i_memory_add(text: str, namespace: str = "vpod_i") -> str:
    """Store a note in the OKTIMAS memory layer under the vpod namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vpod_i_memory_search(query: str, namespace: str = "vpod_i", k: int = 3) -> list:
    """Search OKTIMAS memory for vpod notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vpod_i_get_info() -> dict:
    """Return vpod integration info for discovery/registry."""
    info = {
        "name": "vpod",
        "repo": "https://github.com/capsulerun/vpod",
        "license": "Apache-2.0",
        "package": "vpod",
        "available": _VPOD_I_AVAILABLE,
        "load_error": _VPOD_I_IMPORT_ERROR,
        "capabilities": [
            "is_vpod_i_available",
            "vpod_i_memory_add",
            "vpod_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vpod_i_available",
    "vpod_i_memory_add",
    "vpod_i_memory_search",
    "vpod_i_get_info",
]

if _VPOD_I_AVAILABLE:
    _logger.info("vpod integration loaded")
else:
    _logger.debug("vpod not available - no-op bridge")
