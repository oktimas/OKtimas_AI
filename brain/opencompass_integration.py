"""OpenCompass integration for OKTIMAS.

OpenCompass (Apache-2.0) [B187] — optional Python package bridge with OKTIMAS memory.
https://github.com/open-compass/opencompass

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENCOMPASS_AVAILABLE = False
_OPENCOMPASS_IMPORT_ERROR = None
try:
    import opencompass  # type: ignore
    _OPENCOMPASS_AVAILABLE = True
    _OPENCOMPASS_IMPORT_ERROR = None
except Exception as exc:
    _OPENCOMPASS_AVAILABLE = False
    _OPENCOMPASS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.opencompass")
_ENV_REQUIRED = ()


def is_opencompass_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENCOMPASS_AVAILABLE


def opencompass_memory_add(text: str, namespace: str = "opencompass") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCompass namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencompass_memory_search(query: str, namespace: str = "opencompass", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCompass notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencompass_get_info() -> dict:
    """Return OpenCompass integration info for discovery/registry."""
    info = {
        "name": "OpenCompass",
        "repo": "https://github.com/open-compass/opencompass",
        "license": "Apache-2.0",
        "package": "opencompass",
        "available": _OPENCOMPASS_AVAILABLE,
        "load_error": _OPENCOMPASS_IMPORT_ERROR,
        "capabilities": [
            "is_opencompass_available",
            "opencompass_memory_add",
            "opencompass_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_opencompass_available",
    "opencompass_memory_add",
    "opencompass_memory_search",
    "opencompass_get_info",
]

if _OPENCOMPASS_AVAILABLE:
    _logger.info("OpenCompass integration loaded")
else:
    _logger.debug("OpenCompass not available - no-op bridge")
