"""free-exercise-db integration for OKTIMAS.

free-exercise-db (unverified) [1346] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yuhonas/free-exercise-db

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FREE_EXERCISE_DB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREE_EXERCISE_DB_ENDPOINT = _val
        break
_FREE_EXERCISE_DB_AVAILABLE = bool(_FREE_EXERCISE_DB_ENDPOINT)
_FREE_EXERCISE_DB_IMPORT_ERROR = None if _FREE_EXERCISE_DB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the free-exercise-db adapter"
)


_logger = logging.getLogger("oktimas.free_exercise_db")


def is_free_exercise_db_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREE_EXERCISE_DB_AVAILABLE


def free_exercise_db_memory_add(text: str, namespace: str = "free_exercise_db") -> str:
    """Store a note in the OKTIMAS memory layer under the free-exercise-db namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def free_exercise_db_memory_search(query: str, namespace: str = "free_exercise_db", k: int = 3) -> list:
    """Search OKTIMAS memory for free-exercise-db notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def free_exercise_db_get_info() -> dict:
    """Return free-exercise-db integration info for discovery/registry."""
    return {
        "name": "free-exercise-db",
        "repo": "https://github.com/yuhonas/free-exercise-db",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREE_EXERCISE_DB_AVAILABLE,
        "load_error": _FREE_EXERCISE_DB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_free_exercise_db_available",
            "free_exercise_db_memory_add",
            "free_exercise_db_memory_search",
        ],
    }


__all__ = [
    "is_free_exercise_db_available",
    "free_exercise_db_memory_add",
    "free_exercise_db_memory_search",
    "free_exercise_db_get_info",
]

if _FREE_EXERCISE_DB_AVAILABLE:
    _logger.info("free-exercise-db adapter configured")
else:
    _logger.debug("free-exercise-db adapter not configured")
