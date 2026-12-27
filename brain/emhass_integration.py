"""EMHASS integration for OKTIMAS.

EMHASS (MIT) [314] — optional Python package bridge with OKTIMAS memory.
https://github.com/davidusb-geek/emhass

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EMHASS_AVAILABLE = False
_EMHASS_IMPORT_ERROR = None
try:
    import emhass  # type: ignore
    _EMHASS_AVAILABLE = True
    _EMHASS_IMPORT_ERROR = None
except Exception as exc:
    _EMHASS_AVAILABLE = False
    _EMHASS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.emhass")
_ENV_REQUIRED = ()


def is_emhass_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EMHASS_AVAILABLE


def emhass_memory_add(text: str, namespace: str = "emhass") -> str:
    """Store a note in the OKTIMAS memory layer under the EMHASS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def emhass_memory_search(query: str, namespace: str = "emhass", k: int = 3) -> list:
    """Search OKTIMAS memory for EMHASS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def emhass_get_info() -> dict:
    """Return EMHASS integration info for discovery/registry."""
    info = {
        "name": "EMHASS",
        "repo": "https://github.com/davidusb-geek/emhass",
        "license": "MIT",
        "package": "emhass",
        "available": _EMHASS_AVAILABLE,
        "load_error": _EMHASS_IMPORT_ERROR,
        "capabilities": [
            "is_emhass_available",
            "emhass_memory_add",
            "emhass_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_emhass_available",
    "emhass_memory_add",
    "emhass_memory_search",
    "emhass_get_info",
]

if _EMHASS_AVAILABLE:
    _logger.info("EMHASS integration loaded")
else:
    _logger.debug("EMHASS not available - no-op bridge")
