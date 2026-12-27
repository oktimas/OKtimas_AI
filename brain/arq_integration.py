"""Arq integration for OKTIMAS.

Arq (MIT) [552] — optional Python package bridge with OKTIMAS memory.
https://github.com/python-arq/arq

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ARQ_AVAILABLE = False
_ARQ_IMPORT_ERROR = None
try:
    import arq  # type: ignore
    _ARQ_AVAILABLE = True
    _ARQ_IMPORT_ERROR = None
except BaseException as exc:
    _ARQ_AVAILABLE = False
    _ARQ_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.arq")
_ENV_REQUIRED = ()


def is_arq_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ARQ_AVAILABLE


def arq_memory_add(text: str, namespace: str = "arq") -> str:
    """Store a note in the OKTIMAS memory layer under the Arq namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arq_memory_search(query: str, namespace: str = "arq", k: int = 3) -> list:
    """Search OKTIMAS memory for Arq notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arq_get_info() -> dict:
    """Return Arq integration info for discovery/registry."""
    info = {
        "name": "Arq",
        "repo": "https://github.com/python-arq/arq",
        "license": "MIT",
        "package": "arq",
        "available": _ARQ_AVAILABLE,
        "load_error": _ARQ_IMPORT_ERROR,
        "capabilities": [
            "is_arq_available",
            "arq_memory_add",
            "arq_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_arq_available",
    "arq_memory_add",
    "arq_memory_search",
    "arq_get_info",
]

if _ARQ_AVAILABLE:
    _logger.info("Arq integration loaded")
else:
    _logger.debug("Arq not available - no-op bridge")
