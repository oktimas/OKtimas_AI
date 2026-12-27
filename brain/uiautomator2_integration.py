"""uiautomator2 integration for OKTIMAS.

uiautomator2 (unverified) [50] — optional Python package bridge with OKTIMAS memory.
https://github.com/openatx/uiautomator2

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_UIAUTOMATOR2_AVAILABLE = False
_UIAUTOMATOR2_IMPORT_ERROR = None
try:
    import uiautomator2  # type: ignore
    _UIAUTOMATOR2_AVAILABLE = True
    _UIAUTOMATOR2_IMPORT_ERROR = None
except BaseException as exc:
    _UIAUTOMATOR2_AVAILABLE = False
    _UIAUTOMATOR2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.uiautomator2")
_ENV_REQUIRED = ('UIAUTOMATOR2_URL',)


def is_uiautomator2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _UIAUTOMATOR2_AVAILABLE


def uiautomator2_memory_add(text: str, namespace: str = "uiautomator2") -> str:
    """Store a note in the OKTIMAS memory layer under the uiautomator2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uiautomator2_memory_search(query: str, namespace: str = "uiautomator2", k: int = 3) -> list:
    """Search OKTIMAS memory for uiautomator2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uiautomator2_get_info() -> dict:
    """Return uiautomator2 integration info for discovery/registry."""
    info = {
        "name": "uiautomator2",
        "repo": "https://github.com/openatx/uiautomator2",
        "license": "unverified",
        "package": "uiautomator2",
        "available": _UIAUTOMATOR2_AVAILABLE,
        "load_error": _UIAUTOMATOR2_IMPORT_ERROR,
        "capabilities": [
            "is_uiautomator2_available",
            "uiautomator2_memory_add",
            "uiautomator2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_uiautomator2_available",
    "uiautomator2_memory_add",
    "uiautomator2_memory_search",
    "uiautomator2_get_info",
]

if _UIAUTOMATOR2_AVAILABLE:
    _logger.info("uiautomator2 integration loaded")
else:
    _logger.debug("uiautomator2 not available - no-op bridge")
