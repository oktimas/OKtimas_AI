"""Ruff integration for OKTIMAS.

Ruff (unverified) [480] — optional Python package bridge with OKTIMAS memory.
https://github.com/astral-sh/ruff

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RUFF_AVAILABLE = False
_RUFF_IMPORT_ERROR = None
try:
    import ruff  # type: ignore
    _RUFF_AVAILABLE = True
    _RUFF_IMPORT_ERROR = None
except BaseException as exc:
    _RUFF_AVAILABLE = False
    _RUFF_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ruff")
_ENV_REQUIRED = ()


def is_ruff_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RUFF_AVAILABLE


def ruff_memory_add(text: str, namespace: str = "ruff") -> str:
    """Store a note in the OKTIMAS memory layer under the Ruff namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ruff_memory_search(query: str, namespace: str = "ruff", k: int = 3) -> list:
    """Search OKTIMAS memory for Ruff notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ruff_get_info() -> dict:
    """Return Ruff integration info for discovery/registry."""
    info = {
        "name": "Ruff",
        "repo": "https://github.com/astral-sh/ruff",
        "license": "unverified",
        "package": "ruff",
        "available": _RUFF_AVAILABLE,
        "load_error": _RUFF_IMPORT_ERROR,
        "capabilities": [
            "is_ruff_available",
            "ruff_memory_add",
            "ruff_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ruff_available",
    "ruff_memory_add",
    "ruff_memory_search",
    "ruff_get_info",
]

if _RUFF_AVAILABLE:
    _logger.info("Ruff integration loaded")
else:
    _logger.debug("Ruff not available - no-op bridge")
