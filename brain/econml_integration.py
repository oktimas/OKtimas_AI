"""EconML integration for OKTIMAS.

EconML (MIT) [B350] — optional Python package bridge with OKTIMAS memory.
https://github.com/py-why/EconML

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ECONML_AVAILABLE = False
_ECONML_IMPORT_ERROR = None
try:
    import econml  # type: ignore
    _ECONML_AVAILABLE = True
    _ECONML_IMPORT_ERROR = None
except Exception as exc:
    _ECONML_AVAILABLE = False
    _ECONML_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.econml")
_ENV_REQUIRED = ()


def is_econml_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ECONML_AVAILABLE


def econml_memory_add(text: str, namespace: str = "econml") -> str:
    """Store a note in the OKTIMAS memory layer under the EconML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def econml_memory_search(query: str, namespace: str = "econml", k: int = 3) -> list:
    """Search OKTIMAS memory for EconML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def econml_get_info() -> dict:
    """Return EconML integration info for discovery/registry."""
    info = {
        "name": "EconML",
        "repo": "https://github.com/py-why/EconML",
        "license": "MIT",
        "package": "econml",
        "available": _ECONML_AVAILABLE,
        "load_error": _ECONML_IMPORT_ERROR,
        "capabilities": [
            "is_econml_available",
            "econml_memory_add",
            "econml_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_econml_available",
    "econml_memory_add",
    "econml_memory_search",
    "econml_get_info",
]

if _ECONML_AVAILABLE:
    _logger.info("EconML integration loaded")
else:
    _logger.debug("EconML not available - no-op bridge")
