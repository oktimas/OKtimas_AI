"""Speckle integration for OKTIMAS.

AEC data platform client.
https://github.com/specklesystems/speckle-server

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SPECKLE_AVAILABLE = False
_SPECKLE_IMPORT_ERROR = None
try:
    import specklepy  # type: ignore
    _SPECKLE_AVAILABLE = True
    _SPECKLE_IMPORT_ERROR = None
except Exception as exc:
    _SPECKLE_AVAILABLE = False
    _SPECKLE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.speckle")
_ENV_REQUIRED = ('SPECKLE_SERVER_URL',)


def is_speckle_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SPECKLE_AVAILABLE


def speckle_memory_add(text: str, namespace: str = "speckle") -> str:
    """Store a note in the OKTIMAS memory layer under the Speckle namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def speckle_memory_search(query: str, namespace: str = "speckle", k: int = 3) -> list:
    """Search OKTIMAS memory for Speckle notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def speckle_get_info() -> dict:
    """Return Speckle integration info for discovery/registry."""
    info = {
        "name": "Speckle",
        "repo": "https://github.com/specklesystems/speckle-server",
        "license": "Apache-2.0",
        "package": "specklepy",
        "available": _SPECKLE_AVAILABLE,
        "load_error": _SPECKLE_IMPORT_ERROR,
        "capabilities": [
            "is_speckle_available",
            "speckle_memory_add",
            "speckle_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_speckle_available",
    "speckle_memory_add",
    "speckle_memory_search",
    "speckle_get_info",
]

if _SPECKLE_AVAILABLE:
    _logger.info("Speckle integration loaded")
else:
    _logger.debug("Speckle not available - no-op bridge")
