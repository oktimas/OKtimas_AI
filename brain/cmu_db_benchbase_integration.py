"""cmu-db/benchbase integration for OKTIMAS.

cmu-db/benchbase (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cmu-db/benchbase

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CMU_DB_BENCHBASE_URL',)
_CMU_DB_BENCHBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CMU_DB_BENCHBASE_ENDPOINT = _val
        break
_CMU_DB_BENCHBASE_AVAILABLE = bool(_CMU_DB_BENCHBASE_ENDPOINT)
_CMU_DB_BENCHBASE_IMPORT_ERROR = None if _CMU_DB_BENCHBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cmu-db/benchbase adapter"
)


_logger = logging.getLogger("oktimas.cmu_db_benchbase")


def is_cmu_db_benchbase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CMU_DB_BENCHBASE_AVAILABLE


def cmu_db_benchbase_memory_add(text: str, namespace: str = "cmu_db_benchbase") -> str:
    """Store a note in the OKTIMAS memory layer under the cmu-db/benchbase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cmu_db_benchbase_memory_search(query: str, namespace: str = "cmu_db_benchbase", k: int = 3) -> list:
    """Search OKTIMAS memory for cmu-db/benchbase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cmu_db_benchbase_get_info() -> dict:
    """Return cmu-db/benchbase integration info for discovery/registry."""
    return {
        "name": "cmu-db/benchbase",
        "repo": "https://github.com/cmu-db/benchbase",
        "license": "unverified",
        "kind": "adapter",
        "available": _CMU_DB_BENCHBASE_AVAILABLE,
        "load_error": _CMU_DB_BENCHBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cmu_db_benchbase_available",
            "cmu_db_benchbase_memory_add",
            "cmu_db_benchbase_memory_search",
        ],
    }


__all__ = [
    "is_cmu_db_benchbase_available",
    "cmu_db_benchbase_memory_add",
    "cmu_db_benchbase_memory_search",
    "cmu_db_benchbase_get_info",
]

if _CMU_DB_BENCHBASE_AVAILABLE:
    _logger.info("cmu-db/benchbase adapter configured")
else:
    _logger.debug("cmu-db/benchbase adapter not configured")
