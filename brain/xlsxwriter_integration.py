"""XlsxWriter integration for OKTIMAS.

XlsxWriter (unverified) [671] — optional Python package bridge with OKTIMAS memory.
https://github.com/jmcnamara/XlsxWriter

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_XLSXWRITER_AVAILABLE = False
_XLSXWRITER_IMPORT_ERROR = None
try:
    import xlsxwriter  # type: ignore
    _XLSXWRITER_AVAILABLE = True
    _XLSXWRITER_IMPORT_ERROR = None
except BaseException as exc:
    _XLSXWRITER_AVAILABLE = False
    _XLSXWRITER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.xlsxwriter")
_ENV_REQUIRED = ()


def is_xlsxwriter_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _XLSXWRITER_AVAILABLE


def xlsxwriter_memory_add(text: str, namespace: str = "xlsxwriter") -> str:
    """Store a note in the OKTIMAS memory layer under the XlsxWriter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xlsxwriter_memory_search(query: str, namespace: str = "xlsxwriter", k: int = 3) -> list:
    """Search OKTIMAS memory for XlsxWriter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xlsxwriter_get_info() -> dict:
    """Return XlsxWriter integration info for discovery/registry."""
    info = {
        "name": "XlsxWriter",
        "repo": "https://github.com/jmcnamara/XlsxWriter",
        "license": "unverified",
        "package": "XlsxWriter",
        "available": _XLSXWRITER_AVAILABLE,
        "load_error": _XLSXWRITER_IMPORT_ERROR,
        "capabilities": [
            "is_xlsxwriter_available",
            "xlsxwriter_memory_add",
            "xlsxwriter_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_xlsxwriter_available",
    "xlsxwriter_memory_add",
    "xlsxwriter_memory_search",
    "xlsxwriter_get_info",
]

if _XLSXWRITER_AVAILABLE:
    _logger.info("XlsxWriter integration loaded")
else:
    _logger.debug("XlsxWriter not available - no-op bridge")
