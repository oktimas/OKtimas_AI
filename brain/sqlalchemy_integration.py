"""SQLAlchemy integration for OKTIMAS.

SQLAlchemy (unverified) [547] — optional Python package bridge with OKTIMAS memory.
https://github.com/sqlalchemy/sqlalchemy

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SQLALCHEMY_AVAILABLE = False
_SQLALCHEMY_IMPORT_ERROR = None
try:
    import sqlalchemy  # type: ignore
    _SQLALCHEMY_AVAILABLE = True
    _SQLALCHEMY_IMPORT_ERROR = None
except BaseException as exc:
    _SQLALCHEMY_AVAILABLE = False
    _SQLALCHEMY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sqlalchemy")
_ENV_REQUIRED = ()


def is_sqlalchemy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SQLALCHEMY_AVAILABLE


def sqlalchemy_memory_add(text: str, namespace: str = "sqlalchemy") -> str:
    """Store a note in the OKTIMAS memory layer under the SQLAlchemy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sqlalchemy_memory_search(query: str, namespace: str = "sqlalchemy", k: int = 3) -> list:
    """Search OKTIMAS memory for SQLAlchemy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sqlalchemy_get_info() -> dict:
    """Return SQLAlchemy integration info for discovery/registry."""
    info = {
        "name": "SQLAlchemy",
        "repo": "https://github.com/sqlalchemy/sqlalchemy",
        "license": "unverified",
        "package": "SQLAlchemy",
        "available": _SQLALCHEMY_AVAILABLE,
        "load_error": _SQLALCHEMY_IMPORT_ERROR,
        "capabilities": [
            "is_sqlalchemy_available",
            "sqlalchemy_memory_add",
            "sqlalchemy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sqlalchemy_available",
    "sqlalchemy_memory_add",
    "sqlalchemy_memory_search",
    "sqlalchemy_get_info",
]

if _SQLALCHEMY_AVAILABLE:
    _logger.info("SQLAlchemy integration loaded")
else:
    _logger.debug("SQLAlchemy not available - no-op bridge")
