"""dbos-transact integration for OKTIMAS.

dbos-transact (unverified) [1445] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dbos-inc/dbos-transact-py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DBOS_TRANSACT_PY_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DBOS_TRANSACT_PY_2_ENDPOINT = _val
        break
_DBOS_TRANSACT_PY_2_AVAILABLE = bool(_DBOS_TRANSACT_PY_2_ENDPOINT)
_DBOS_TRANSACT_PY_2_IMPORT_ERROR = None if _DBOS_TRANSACT_PY_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dbos-transact adapter"
)


_logger = logging.getLogger("oktimas.dbos_transact_py_2")


def is_dbos_transact_py_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DBOS_TRANSACT_PY_2_AVAILABLE


def dbos_transact_py_2_memory_add(text: str, namespace: str = "dbos_transact_py_2") -> str:
    """Store a note in the OKTIMAS memory layer under the dbos-transact namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dbos_transact_py_2_memory_search(query: str, namespace: str = "dbos_transact_py_2", k: int = 3) -> list:
    """Search OKTIMAS memory for dbos-transact notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dbos_transact_py_2_get_info() -> dict:
    """Return dbos-transact integration info for discovery/registry."""
    return {
        "name": "dbos-transact",
        "repo": "https://github.com/dbos-inc/dbos-transact-py",
        "license": "unverified",
        "kind": "adapter",
        "available": _DBOS_TRANSACT_PY_2_AVAILABLE,
        "load_error": _DBOS_TRANSACT_PY_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dbos_transact_py_2_available",
            "dbos_transact_py_2_memory_add",
            "dbos_transact_py_2_memory_search",
        ],
    }


__all__ = [
    "is_dbos_transact_py_2_available",
    "dbos_transact_py_2_memory_add",
    "dbos_transact_py_2_memory_search",
    "dbos_transact_py_2_get_info",
]

if _DBOS_TRANSACT_PY_2_AVAILABLE:
    _logger.info("dbos-transact adapter configured")
else:
    _logger.debug("dbos-transact adapter not configured")
