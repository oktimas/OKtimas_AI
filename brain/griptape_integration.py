"""Griptape integration for OKTIMAS.

Griptape (Apache-2.0) [B16] — optional Python package bridge with OKTIMAS memory.
https://github.com/griptape-ai/griptape

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GRIPTAPE_AVAILABLE = False
_GRIPTAPE_IMPORT_ERROR = None
try:
    import griptape  # type: ignore
    _GRIPTAPE_AVAILABLE = True
    _GRIPTAPE_IMPORT_ERROR = None
except Exception as exc:
    _GRIPTAPE_AVAILABLE = False
    _GRIPTAPE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.griptape")
_ENV_REQUIRED = ()


def is_griptape_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GRIPTAPE_AVAILABLE


def griptape_memory_add(text: str, namespace: str = "griptape") -> str:
    """Store a note in the OKTIMAS memory layer under the Griptape namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def griptape_memory_search(query: str, namespace: str = "griptape", k: int = 3) -> list:
    """Search OKTIMAS memory for Griptape notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def griptape_get_info() -> dict:
    """Return Griptape integration info for discovery/registry."""
    info = {
        "name": "Griptape",
        "repo": "https://github.com/griptape-ai/griptape",
        "license": "Apache-2.0",
        "package": "griptape",
        "available": _GRIPTAPE_AVAILABLE,
        "load_error": _GRIPTAPE_IMPORT_ERROR,
        "capabilities": [
            "is_griptape_available",
            "griptape_memory_add",
            "griptape_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_griptape_available",
    "griptape_memory_add",
    "griptape_memory_search",
    "griptape_get_info",
]

if _GRIPTAPE_AVAILABLE:
    _logger.info("Griptape integration loaded")
else:
    _logger.debug("Griptape not available - no-op bridge")
