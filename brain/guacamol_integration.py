"""GuacaMol integration for OKTIMAS.

GuacaMol (MIT) [982] — optional Python package bridge with OKTIMAS memory.
https://github.com/BenevolentAI/guacamol

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GUACAMOL_AVAILABLE = False
_GUACAMOL_IMPORT_ERROR = None
try:
    import guacamol  # type: ignore
    _GUACAMOL_AVAILABLE = True
    _GUACAMOL_IMPORT_ERROR = None
except BaseException as exc:
    _GUACAMOL_AVAILABLE = False
    _GUACAMOL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.guacamol")
_ENV_REQUIRED = ()


def is_guacamol_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GUACAMOL_AVAILABLE


def guacamol_memory_add(text: str, namespace: str = "guacamol") -> str:
    """Store a note in the OKTIMAS memory layer under the GuacaMol namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def guacamol_memory_search(query: str, namespace: str = "guacamol", k: int = 3) -> list:
    """Search OKTIMAS memory for GuacaMol notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def guacamol_get_info() -> dict:
    """Return GuacaMol integration info for discovery/registry."""
    info = {
        "name": "GuacaMol",
        "repo": "https://github.com/BenevolentAI/guacamol",
        "license": "MIT",
        "package": "guacamol",
        "available": _GUACAMOL_AVAILABLE,
        "load_error": _GUACAMOL_IMPORT_ERROR,
        "capabilities": [
            "is_guacamol_available",
            "guacamol_memory_add",
            "guacamol_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_guacamol_available",
    "guacamol_memory_add",
    "guacamol_memory_search",
    "guacamol_get_info",
]

if _GUACAMOL_AVAILABLE:
    _logger.info("GuacaMol integration loaded")
else:
    _logger.debug("GuacaMol not available - no-op bridge")
