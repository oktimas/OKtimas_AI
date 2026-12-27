"""DBOS Transact integration for OKTIMAS.

DBOS Transact (unverified) [568] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dbos-inc/dbos-transact-py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DBOS_TRANSACT_PY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DBOS_TRANSACT_PY_ENDPOINT = _val
        break
_DBOS_TRANSACT_PY_AVAILABLE = bool(_DBOS_TRANSACT_PY_ENDPOINT)
_DBOS_TRANSACT_PY_IMPORT_ERROR = None if _DBOS_TRANSACT_PY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DBOS Transact adapter"
)


_logger = logging.getLogger("oktimas.dbos_transact_py")


def is_dbos_transact_py_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DBOS_TRANSACT_PY_AVAILABLE


def dbos_transact_py_memory_add(text: str, namespace: str = "dbos_transact_py") -> str:
    """Store a note in the OKTIMAS memory layer under the DBOS Transact namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dbos_transact_py_memory_search(query: str, namespace: str = "dbos_transact_py", k: int = 3) -> list:
    """Search OKTIMAS memory for DBOS Transact notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dbos_transact_py_get_info() -> dict:
    """Return DBOS Transact integration info for discovery/registry."""
    return {
        "name": "DBOS Transact",
        "repo": "https://github.com/dbos-inc/dbos-transact-py",
        "license": "unverified",
        "kind": "adapter",
        "available": _DBOS_TRANSACT_PY_AVAILABLE,
        "load_error": _DBOS_TRANSACT_PY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dbos_transact_py_available",
            "dbos_transact_py_memory_add",
            "dbos_transact_py_memory_search",
        ],
    }


__all__ = [
    "is_dbos_transact_py_available",
    "dbos_transact_py_memory_add",
    "dbos_transact_py_memory_search",
    "dbos_transact_py_get_info",
]

if _DBOS_TRANSACT_PY_AVAILABLE:
    _logger.info("DBOS Transact adapter configured")
else:
    _logger.debug("DBOS Transact adapter not configured")
