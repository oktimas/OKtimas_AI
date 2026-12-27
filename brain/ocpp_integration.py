"""ocpp integration for OKTIMAS.

ocpp (MIT) [312] — optional Python package bridge with OKTIMAS memory.
https://github.com/mobilityhouse/ocpp

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OCPP_AVAILABLE = False
_OCPP_IMPORT_ERROR = None
try:
    import ocpp  # type: ignore
    _OCPP_AVAILABLE = True
    _OCPP_IMPORT_ERROR = None
except Exception as exc:
    _OCPP_AVAILABLE = False
    _OCPP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ocpp")
_ENV_REQUIRED = ()


def is_ocpp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OCPP_AVAILABLE


def ocpp_memory_add(text: str, namespace: str = "ocpp") -> str:
    """Store a note in the OKTIMAS memory layer under the ocpp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ocpp_memory_search(query: str, namespace: str = "ocpp", k: int = 3) -> list:
    """Search OKTIMAS memory for ocpp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ocpp_get_info() -> dict:
    """Return ocpp integration info for discovery/registry."""
    info = {
        "name": "ocpp",
        "repo": "https://github.com/mobilityhouse/ocpp",
        "license": "MIT",
        "package": "ocpp",
        "available": _OCPP_AVAILABLE,
        "load_error": _OCPP_IMPORT_ERROR,
        "capabilities": [
            "is_ocpp_available",
            "ocpp_memory_add",
            "ocpp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ocpp_available",
    "ocpp_memory_add",
    "ocpp_memory_search",
    "ocpp_get_info",
]

if _OCPP_AVAILABLE:
    _logger.info("ocpp integration loaded")
else:
    _logger.debug("ocpp not available - no-op bridge")
