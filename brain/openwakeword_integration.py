"""openWakeWord integration for OKTIMAS.

openWakeWord (Apache Software License) [206] — optional Python package bridge with OKTIMAS memory.
https://github.com/dscripka/openWakeWord

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENWAKEWORD_AVAILABLE = False
_OPENWAKEWORD_IMPORT_ERROR = None
try:
    import openwakeword  # type: ignore
    _OPENWAKEWORD_AVAILABLE = True
    _OPENWAKEWORD_IMPORT_ERROR = None
except BaseException as exc:
    _OPENWAKEWORD_AVAILABLE = False
    _OPENWAKEWORD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openwakeword")
_ENV_REQUIRED = ('OPENWAKEWORD_URL',)


def is_openwakeword_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENWAKEWORD_AVAILABLE


def openwakeword_memory_add(text: str, namespace: str = "openwakeword") -> str:
    """Store a note in the OKTIMAS memory layer under the openWakeWord namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwakeword_memory_search(query: str, namespace: str = "openwakeword", k: int = 3) -> list:
    """Search OKTIMAS memory for openWakeWord notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwakeword_get_info() -> dict:
    """Return openWakeWord integration info for discovery/registry."""
    info = {
        "name": "openWakeWord",
        "repo": "https://github.com/dscripka/openWakeWord",
        "license": "Apache Software License",
        "package": "openwakeword",
        "available": _OPENWAKEWORD_AVAILABLE,
        "load_error": _OPENWAKEWORD_IMPORT_ERROR,
        "capabilities": [
            "is_openwakeword_available",
            "openwakeword_memory_add",
            "openwakeword_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openwakeword_available",
    "openwakeword_memory_add",
    "openwakeword_memory_search",
    "openwakeword_get_info",
]

if _OPENWAKEWORD_AVAILABLE:
    _logger.info("openWakeWord integration loaded")
else:
    _logger.debug("openWakeWord not available - no-op bridge")
