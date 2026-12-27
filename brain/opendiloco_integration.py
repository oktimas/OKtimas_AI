"""OpenDiLoCo integration for OKTIMAS.

OpenDiLoCo (MIT License) [401] — optional Python package bridge with OKTIMAS memory.
https://github.com/PrimeIntellect-ai/OpenDiLoCo

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENDILOCO_AVAILABLE = False
_OPENDILOCO_IMPORT_ERROR = None
try:
    import opendiloco  # type: ignore
    _OPENDILOCO_AVAILABLE = True
    _OPENDILOCO_IMPORT_ERROR = None
except BaseException as exc:
    _OPENDILOCO_AVAILABLE = False
    _OPENDILOCO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.opendiloco")
_ENV_REQUIRED = ('OPENDILOCO_URL',)


def is_opendiloco_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENDILOCO_AVAILABLE


def opendiloco_memory_add(text: str, namespace: str = "opendiloco") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenDiLoCo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opendiloco_memory_search(query: str, namespace: str = "opendiloco", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenDiLoCo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opendiloco_get_info() -> dict:
    """Return OpenDiLoCo integration info for discovery/registry."""
    info = {
        "name": "OpenDiLoCo",
        "repo": "https://github.com/PrimeIntellect-ai/OpenDiLoCo",
        "license": "MIT License",
        "package": "opendiloco",
        "available": _OPENDILOCO_AVAILABLE,
        "load_error": _OPENDILOCO_IMPORT_ERROR,
        "capabilities": [
            "is_opendiloco_available",
            "opendiloco_memory_add",
            "opendiloco_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_opendiloco_available",
    "opendiloco_memory_add",
    "opendiloco_memory_search",
    "opendiloco_get_info",
]

if _OPENDILOCO_AVAILABLE:
    _logger.info("OpenDiLoCo integration loaded")
else:
    _logger.debug("OpenDiLoCo not available - no-op bridge")
