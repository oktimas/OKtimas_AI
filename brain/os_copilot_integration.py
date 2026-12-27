"""OS-Copilot integration for OKTIMAS.

OS-Copilot (MIT) [3] — optional Python package bridge with OKTIMAS memory.
https://github.com/OS-Copilot/OS-Copilot

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OS_COPILOT_AVAILABLE = False
_OS_COPILOT_IMPORT_ERROR = None
try:
    import os_copilot  # type: ignore
    _OS_COPILOT_AVAILABLE = True
    _OS_COPILOT_IMPORT_ERROR = None
except BaseException as exc:
    _OS_COPILOT_AVAILABLE = False
    _OS_COPILOT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.os_copilot")
_ENV_REQUIRED = ('OS_COPILOT_URL',)


def is_os_copilot_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OS_COPILOT_AVAILABLE


def os_copilot_memory_add(text: str, namespace: str = "os_copilot") -> str:
    """Store a note in the OKTIMAS memory layer under the OS-Copilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def os_copilot_memory_search(query: str, namespace: str = "os_copilot", k: int = 3) -> list:
    """Search OKTIMAS memory for OS-Copilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def os_copilot_get_info() -> dict:
    """Return OS-Copilot integration info for discovery/registry."""
    info = {
        "name": "OS-Copilot",
        "repo": "https://github.com/OS-Copilot/OS-Copilot",
        "license": "MIT",
        "package": "os-copilot",
        "available": _OS_COPILOT_AVAILABLE,
        "load_error": _OS_COPILOT_IMPORT_ERROR,
        "capabilities": [
            "is_os_copilot_available",
            "os_copilot_memory_add",
            "os_copilot_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_os_copilot_available",
    "os_copilot_memory_add",
    "os_copilot_memory_search",
    "os_copilot_get_info",
]

if _OS_COPILOT_AVAILABLE:
    _logger.info("OS-Copilot integration loaded")
else:
    _logger.debug("OS-Copilot not available - no-op bridge")
