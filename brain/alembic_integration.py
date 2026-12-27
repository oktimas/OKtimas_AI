"""Alembic integration for OKTIMAS.

Alembic (unverified) [548] — optional Python package bridge with OKTIMAS memory.
https://github.com/sqlalchemy/alembic

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ALEMBIC_AVAILABLE = False
_ALEMBIC_IMPORT_ERROR = None
try:
    import alembic  # type: ignore
    _ALEMBIC_AVAILABLE = True
    _ALEMBIC_IMPORT_ERROR = None
except BaseException as exc:
    _ALEMBIC_AVAILABLE = False
    _ALEMBIC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.alembic")
_ENV_REQUIRED = ()


def is_alembic_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ALEMBIC_AVAILABLE


def alembic_memory_add(text: str, namespace: str = "alembic") -> str:
    """Store a note in the OKTIMAS memory layer under the Alembic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alembic_memory_search(query: str, namespace: str = "alembic", k: int = 3) -> list:
    """Search OKTIMAS memory for Alembic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alembic_get_info() -> dict:
    """Return Alembic integration info for discovery/registry."""
    info = {
        "name": "Alembic",
        "repo": "https://github.com/sqlalchemy/alembic",
        "license": "unverified",
        "package": "alembic",
        "available": _ALEMBIC_AVAILABLE,
        "load_error": _ALEMBIC_IMPORT_ERROR,
        "capabilities": [
            "is_alembic_available",
            "alembic_memory_add",
            "alembic_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_alembic_available",
    "alembic_memory_add",
    "alembic_memory_search",
    "alembic_get_info",
]

if _ALEMBIC_AVAILABLE:
    _logger.info("Alembic integration loaded")
else:
    _logger.debug("Alembic not available - no-op bridge")
