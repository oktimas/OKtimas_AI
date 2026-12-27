"""Foolbox integration for OKTIMAS.

Foolbox (MIT) [B224] — optional Python package bridge with OKTIMAS memory.
https://github.com/bethgelab/foolbox

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FOOLBOX_AVAILABLE = False
_FOOLBOX_IMPORT_ERROR = None
try:
    import foolbox  # type: ignore
    _FOOLBOX_AVAILABLE = True
    _FOOLBOX_IMPORT_ERROR = None
except Exception as exc:
    _FOOLBOX_AVAILABLE = False
    _FOOLBOX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.foolbox")
_ENV_REQUIRED = ()


def is_foolbox_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FOOLBOX_AVAILABLE


def foolbox_memory_add(text: str, namespace: str = "foolbox") -> str:
    """Store a note in the OKTIMAS memory layer under the Foolbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def foolbox_memory_search(query: str, namespace: str = "foolbox", k: int = 3) -> list:
    """Search OKTIMAS memory for Foolbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def foolbox_get_info() -> dict:
    """Return Foolbox integration info for discovery/registry."""
    info = {
        "name": "Foolbox",
        "repo": "https://github.com/bethgelab/foolbox",
        "license": "MIT",
        "package": "foolbox",
        "available": _FOOLBOX_AVAILABLE,
        "load_error": _FOOLBOX_IMPORT_ERROR,
        "capabilities": [
            "is_foolbox_available",
            "foolbox_memory_add",
            "foolbox_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_foolbox_available",
    "foolbox_memory_add",
    "foolbox_memory_search",
    "foolbox_get_info",
]

if _FOOLBOX_AVAILABLE:
    _logger.info("Foolbox integration loaded")
else:
    _logger.debug("Foolbox not available - no-op bridge")
