"""TDC integration for OKTIMAS.

TDC (MIT) [973] — optional Python package bridge with OKTIMAS memory.
https://github.com/mims-harvard/TDC

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TDC_AVAILABLE = False
_TDC_IMPORT_ERROR = None
try:
    import tdc  # type: ignore
    _TDC_AVAILABLE = True
    _TDC_IMPORT_ERROR = None
except BaseException as exc:
    _TDC_AVAILABLE = False
    _TDC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tdc")
_ENV_REQUIRED = ()


def is_tdc_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TDC_AVAILABLE


def tdc_memory_add(text: str, namespace: str = "tdc") -> str:
    """Store a note in the OKTIMAS memory layer under the TDC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tdc_memory_search(query: str, namespace: str = "tdc", k: int = 3) -> list:
    """Search OKTIMAS memory for TDC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tdc_get_info() -> dict:
    """Return TDC integration info for discovery/registry."""
    info = {
        "name": "TDC",
        "repo": "https://github.com/mims-harvard/TDC",
        "license": "MIT",
        "package": "PyTDC",
        "available": _TDC_AVAILABLE,
        "load_error": _TDC_IMPORT_ERROR,
        "capabilities": [
            "is_tdc_available",
            "tdc_memory_add",
            "tdc_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tdc_available",
    "tdc_memory_add",
    "tdc_memory_search",
    "tdc_get_info",
]

if _TDC_AVAILABLE:
    _logger.info("TDC integration loaded")
else:
    _logger.debug("TDC not available - no-op bridge")
