"""Windows-Use integration for OKTIMAS.

Windows-Use (MIT License) [15] — optional Python package bridge with OKTIMAS memory.
https://github.com/Jeomon/Windows-Use

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WINDOWS_USE_AVAILABLE = False
_WINDOWS_USE_IMPORT_ERROR = None
try:
    import windows_use  # type: ignore
    _WINDOWS_USE_AVAILABLE = True
    _WINDOWS_USE_IMPORT_ERROR = None
except BaseException as exc:
    _WINDOWS_USE_AVAILABLE = False
    _WINDOWS_USE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.windows_use")
_ENV_REQUIRED = ('WINDOWS_USE_URL',)


def is_windows_use_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WINDOWS_USE_AVAILABLE


def windows_use_memory_add(text: str, namespace: str = "windows_use") -> str:
    """Store a note in the OKTIMAS memory layer under the Windows-Use namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def windows_use_memory_search(query: str, namespace: str = "windows_use", k: int = 3) -> list:
    """Search OKTIMAS memory for Windows-Use notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def windows_use_get_info() -> dict:
    """Return Windows-Use integration info for discovery/registry."""
    info = {
        "name": "Windows-Use",
        "repo": "https://github.com/Jeomon/Windows-Use",
        "license": "MIT License",
        "package": "windows-use",
        "available": _WINDOWS_USE_AVAILABLE,
        "load_error": _WINDOWS_USE_IMPORT_ERROR,
        "capabilities": [
            "is_windows_use_available",
            "windows_use_memory_add",
            "windows_use_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_windows_use_available",
    "windows_use_memory_add",
    "windows_use_memory_search",
    "windows_use_get_info",
]

if _WINDOWS_USE_AVAILABLE:
    _logger.info("Windows-Use integration loaded")
else:
    _logger.debug("Windows-Use not available - no-op bridge")
