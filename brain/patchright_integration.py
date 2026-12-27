"""Patchright integration for OKTIMAS.

Patchright (unverified) [31] — optional Python package bridge with OKTIMAS memory.
https://github.com/Kaliiiiiiiiii-Vinyzu/patchright

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PATCHRIGHT_AVAILABLE = False
_PATCHRIGHT_IMPORT_ERROR = None
try:
    import patchright  # type: ignore
    _PATCHRIGHT_AVAILABLE = True
    _PATCHRIGHT_IMPORT_ERROR = None
except BaseException as exc:
    _PATCHRIGHT_AVAILABLE = False
    _PATCHRIGHT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.patchright")
_ENV_REQUIRED = ('PATCHRIGHT_URL',)


def is_patchright_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PATCHRIGHT_AVAILABLE


def patchright_memory_add(text: str, namespace: str = "patchright") -> str:
    """Store a note in the OKTIMAS memory layer under the Patchright namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def patchright_memory_search(query: str, namespace: str = "patchright", k: int = 3) -> list:
    """Search OKTIMAS memory for Patchright notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def patchright_get_info() -> dict:
    """Return Patchright integration info for discovery/registry."""
    info = {
        "name": "Patchright",
        "repo": "https://github.com/Kaliiiiiiiiii-Vinyzu/patchright",
        "license": "unverified",
        "package": "patchright",
        "available": _PATCHRIGHT_AVAILABLE,
        "load_error": _PATCHRIGHT_IMPORT_ERROR,
        "capabilities": [
            "is_patchright_available",
            "patchright_memory_add",
            "patchright_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_patchright_available",
    "patchright_memory_add",
    "patchright_memory_search",
    "patchright_get_info",
]

if _PATCHRIGHT_AVAILABLE:
    _logger.info("Patchright integration loaded")
else:
    _logger.debug("Patchright not available - no-op bridge")
