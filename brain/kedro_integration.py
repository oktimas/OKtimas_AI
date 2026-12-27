"""Kedro integration for OKTIMAS.

Kedro (Apache-2.0) [B334] — optional Python package bridge with OKTIMAS memory.
https://github.com/kedro-org/kedro

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KEDRO_AVAILABLE = False
_KEDRO_IMPORT_ERROR = None
try:
    import kedro  # type: ignore
    _KEDRO_AVAILABLE = True
    _KEDRO_IMPORT_ERROR = None
except Exception as exc:
    _KEDRO_AVAILABLE = False
    _KEDRO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kedro")
_ENV_REQUIRED = ()


def is_kedro_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KEDRO_AVAILABLE


def kedro_memory_add(text: str, namespace: str = "kedro") -> str:
    """Store a note in the OKTIMAS memory layer under the Kedro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kedro_memory_search(query: str, namespace: str = "kedro", k: int = 3) -> list:
    """Search OKTIMAS memory for Kedro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kedro_get_info() -> dict:
    """Return Kedro integration info for discovery/registry."""
    info = {
        "name": "Kedro",
        "repo": "https://github.com/kedro-org/kedro",
        "license": "Apache-2.0",
        "package": "kedro",
        "available": _KEDRO_AVAILABLE,
        "load_error": _KEDRO_IMPORT_ERROR,
        "capabilities": [
            "is_kedro_available",
            "kedro_memory_add",
            "kedro_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kedro_available",
    "kedro_memory_add",
    "kedro_memory_search",
    "kedro_get_info",
]

if _KEDRO_AVAILABLE:
    _logger.info("Kedro integration loaded")
else:
    _logger.debug("Kedro not available - no-op bridge")
