"""WeasyPrint integration for OKTIMAS.

WeasyPrint (BSD License) [674] — optional Python package bridge with OKTIMAS memory.
https://github.com/Kozea/WeasyPrint

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WEASYPRINT_AVAILABLE = False
_WEASYPRINT_IMPORT_ERROR = None
try:
    import weasyprint  # type: ignore
    _WEASYPRINT_AVAILABLE = True
    _WEASYPRINT_IMPORT_ERROR = None
except BaseException as exc:
    _WEASYPRINT_AVAILABLE = False
    _WEASYPRINT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.weasyprint")
_ENV_REQUIRED = ()


def is_weasyprint_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WEASYPRINT_AVAILABLE


def weasyprint_memory_add(text: str, namespace: str = "weasyprint") -> str:
    """Store a note in the OKTIMAS memory layer under the WeasyPrint namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def weasyprint_memory_search(query: str, namespace: str = "weasyprint", k: int = 3) -> list:
    """Search OKTIMAS memory for WeasyPrint notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def weasyprint_get_info() -> dict:
    """Return WeasyPrint integration info for discovery/registry."""
    info = {
        "name": "WeasyPrint",
        "repo": "https://github.com/Kozea/WeasyPrint",
        "license": "BSD License",
        "package": "weasyprint",
        "available": _WEASYPRINT_AVAILABLE,
        "load_error": _WEASYPRINT_IMPORT_ERROR,
        "capabilities": [
            "is_weasyprint_available",
            "weasyprint_memory_add",
            "weasyprint_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_weasyprint_available",
    "weasyprint_memory_add",
    "weasyprint_memory_search",
    "weasyprint_get_info",
]

if _WEASYPRINT_AVAILABLE:
    _logger.info("WeasyPrint integration loaded")
else:
    _logger.debug("WeasyPrint not available - no-op bridge")
