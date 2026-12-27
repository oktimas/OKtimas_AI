"""Kats integration for OKTIMAS.

Kats (MIT) [373] — optional Python package bridge with OKTIMAS memory.
https://github.com/facebookresearch/Kats

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KATS_AVAILABLE = False
_KATS_IMPORT_ERROR = None
try:
    import kats  # type: ignore
    _KATS_AVAILABLE = True
    _KATS_IMPORT_ERROR = None
except BaseException as exc:
    _KATS_AVAILABLE = False
    _KATS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kats")
_ENV_REQUIRED = ()


def is_kats_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KATS_AVAILABLE


def kats_memory_add(text: str, namespace: str = "kats") -> str:
    """Store a note in the OKTIMAS memory layer under the Kats namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kats_memory_search(query: str, namespace: str = "kats", k: int = 3) -> list:
    """Search OKTIMAS memory for Kats notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kats_get_info() -> dict:
    """Return Kats integration info for discovery/registry."""
    info = {
        "name": "Kats",
        "repo": "https://github.com/facebookresearch/Kats",
        "license": "MIT",
        "package": "kats",
        "available": _KATS_AVAILABLE,
        "load_error": _KATS_IMPORT_ERROR,
        "capabilities": [
            "is_kats_available",
            "kats_memory_add",
            "kats_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kats_available",
    "kats_memory_add",
    "kats_memory_search",
    "kats_get_info",
]

if _KATS_AVAILABLE:
    _logger.info("Kats integration loaded")
else:
    _logger.debug("Kats not available - no-op bridge")
