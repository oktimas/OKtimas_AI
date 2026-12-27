"""invoice2data integration for OKTIMAS.

invoice2data (MIT) [1606] — optional Python package bridge with OKTIMAS memory.
https://github.com/invoice-x/invoice2data

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INVOICE2DATA_2_AVAILABLE = False
_INVOICE2DATA_2_IMPORT_ERROR = None
try:
    import invoice2data  # type: ignore
    _INVOICE2DATA_2_AVAILABLE = True
    _INVOICE2DATA_2_IMPORT_ERROR = None
except BaseException as exc:
    _INVOICE2DATA_2_AVAILABLE = False
    _INVOICE2DATA_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.invoice2data_2")
_ENV_REQUIRED = ()


def is_invoice2data_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INVOICE2DATA_2_AVAILABLE


def invoice2data_2_memory_add(text: str, namespace: str = "invoice2data_2") -> str:
    """Store a note in the OKTIMAS memory layer under the invoice2data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def invoice2data_2_memory_search(query: str, namespace: str = "invoice2data_2", k: int = 3) -> list:
    """Search OKTIMAS memory for invoice2data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def invoice2data_2_get_info() -> dict:
    """Return invoice2data integration info for discovery/registry."""
    info = {
        "name": "invoice2data",
        "repo": "https://github.com/invoice-x/invoice2data",
        "license": "MIT",
        "package": "invoice2data",
        "available": _INVOICE2DATA_2_AVAILABLE,
        "load_error": _INVOICE2DATA_2_IMPORT_ERROR,
        "capabilities": [
            "is_invoice2data_2_available",
            "invoice2data_2_memory_add",
            "invoice2data_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_invoice2data_2_available",
    "invoice2data_2_memory_add",
    "invoice2data_2_memory_search",
    "invoice2data_2_get_info",
]

if _INVOICE2DATA_2_AVAILABLE:
    _logger.info("invoice2data integration loaded")
else:
    _logger.debug("invoice2data not available - no-op bridge")
