"""FoundationDB integration for OKTIMAS.

FoundationDB (unverified) [456] — optional Python package bridge with OKTIMAS memory.
https://github.com/apple/foundationdb

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FOUNDATIONDB_AVAILABLE = False
_FOUNDATIONDB_IMPORT_ERROR = None
try:
    import fdb  # type: ignore  # pip package: foundationdb
    _FOUNDATIONDB_AVAILABLE = True
    _FOUNDATIONDB_IMPORT_ERROR = None
except BaseException as exc:
    _FOUNDATIONDB_AVAILABLE = False
    _FOUNDATIONDB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.foundationdb")
_ENV_REQUIRED = ('FOUNDATIONDB_URL',)


def is_foundationdb_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FOUNDATIONDB_AVAILABLE


def foundationdb_memory_add(text: str, namespace: str = "foundationdb") -> str:
    """Store a note in the OKTIMAS memory layer under the FoundationDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def foundationdb_memory_search(query: str, namespace: str = "foundationdb", k: int = 3) -> list:
    """Search OKTIMAS memory for FoundationDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def foundationdb_get_info() -> dict:
    """Return FoundationDB integration info for discovery/registry."""
    info = {
        "name": "FoundationDB",
        "repo": "https://github.com/apple/foundationdb",
        "license": "unverified",
        "package": "foundationdb",
        "available": _FOUNDATIONDB_AVAILABLE,
        "load_error": _FOUNDATIONDB_IMPORT_ERROR,
        "capabilities": [
            "is_foundationdb_available",
            "foundationdb_memory_add",
            "foundationdb_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_foundationdb_available",
    "foundationdb_memory_add",
    "foundationdb_memory_search",
    "foundationdb_get_info",
]

if _FOUNDATIONDB_AVAILABLE:
    _logger.info("FoundationDB integration loaded")
else:
    _logger.debug("FoundationDB not available - no-op bridge")
