"""SQLModel integration for OKTIMAS.

SQLModel (unverified) [549] — optional Python package bridge with OKTIMAS memory.
https://github.com/fastapi/sqlmodel

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SQLMODEL_AVAILABLE = False
_SQLMODEL_IMPORT_ERROR = None
try:
    import sqlmodel  # type: ignore
    _SQLMODEL_AVAILABLE = True
    _SQLMODEL_IMPORT_ERROR = None
except BaseException as exc:
    _SQLMODEL_AVAILABLE = False
    _SQLMODEL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sqlmodel")
_ENV_REQUIRED = ()


def is_sqlmodel_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SQLMODEL_AVAILABLE


def sqlmodel_memory_add(text: str, namespace: str = "sqlmodel") -> str:
    """Store a note in the OKTIMAS memory layer under the SQLModel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sqlmodel_memory_search(query: str, namespace: str = "sqlmodel", k: int = 3) -> list:
    """Search OKTIMAS memory for SQLModel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sqlmodel_get_info() -> dict:
    """Return SQLModel integration info for discovery/registry."""
    info = {
        "name": "SQLModel",
        "repo": "https://github.com/fastapi/sqlmodel",
        "license": "unverified",
        "package": "sqlmodel",
        "available": _SQLMODEL_AVAILABLE,
        "load_error": _SQLMODEL_IMPORT_ERROR,
        "capabilities": [
            "is_sqlmodel_available",
            "sqlmodel_memory_add",
            "sqlmodel_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sqlmodel_available",
    "sqlmodel_memory_add",
    "sqlmodel_memory_search",
    "sqlmodel_get_info",
]

if _SQLMODEL_AVAILABLE:
    _logger.info("SQLModel integration loaded")
else:
    _logger.debug("SQLModel not available - no-op bridge")
