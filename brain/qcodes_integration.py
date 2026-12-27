"""microsoft/Qcodes integration for OKTIMAS.

microsoft/Qcodes (unverified) [1309] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/Qcodes

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_QCODES_AVAILABLE = False
_QCODES_IMPORT_ERROR = None
try:
    import qcodes  # type: ignore
    _QCODES_AVAILABLE = True
    _QCODES_IMPORT_ERROR = None
except BaseException as exc:
    _QCODES_AVAILABLE = False
    _QCODES_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.qcodes")
_ENV_REQUIRED = ()


def is_qcodes_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _QCODES_AVAILABLE


def qcodes_memory_add(text: str, namespace: str = "qcodes") -> str:
    """Store a note in the OKTIMAS memory layer under the microsoft/Qcodes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qcodes_memory_search(query: str, namespace: str = "qcodes", k: int = 3) -> list:
    """Search OKTIMAS memory for microsoft/Qcodes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qcodes_get_info() -> dict:
    """Return microsoft/Qcodes integration info for discovery/registry."""
    info = {
        "name": "microsoft/Qcodes",
        "repo": "https://github.com/microsoft/Qcodes",
        "license": "unverified",
        "package": "qcodes",
        "available": _QCODES_AVAILABLE,
        "load_error": _QCODES_IMPORT_ERROR,
        "capabilities": [
            "is_qcodes_available",
            "qcodes_memory_add",
            "qcodes_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_qcodes_available",
    "qcodes_memory_add",
    "qcodes_memory_search",
    "qcodes_get_info",
]

if _QCODES_AVAILABLE:
    _logger.info("microsoft/Qcodes integration loaded")
else:
    _logger.debug("microsoft/Qcodes not available - no-op bridge")
