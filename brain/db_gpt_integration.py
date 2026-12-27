"""DB-GPT integration for OKTIMAS.

DB-GPT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eosphoros-ai/db-gpt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DB_GPT_URL',)
_DB_GPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DB_GPT_ENDPOINT = _val
        break
_DB_GPT_AVAILABLE = bool(_DB_GPT_ENDPOINT)
_DB_GPT_IMPORT_ERROR = None if _DB_GPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DB-GPT adapter"
)


_logger = logging.getLogger("oktimas.db_gpt")


def is_db_gpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DB_GPT_AVAILABLE


def db_gpt_memory_add(text: str, namespace: str = "db_gpt") -> str:
    """Store a note in the OKTIMAS memory layer under the DB-GPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def db_gpt_memory_search(query: str, namespace: str = "db_gpt", k: int = 3) -> list:
    """Search OKTIMAS memory for DB-GPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def db_gpt_get_info() -> dict:
    """Return DB-GPT integration info for discovery/registry."""
    return {
        "name": "DB-GPT",
        "repo": "https://github.com/eosphoros-ai/db-gpt",
        "license": "unverified",
        "kind": "adapter",
        "available": _DB_GPT_AVAILABLE,
        "load_error": _DB_GPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_db_gpt_available",
            "db_gpt_memory_add",
            "db_gpt_memory_search",
        ],
    }


__all__ = [
    "is_db_gpt_available",
    "db_gpt_memory_add",
    "db_gpt_memory_search",
    "db_gpt_get_info",
]

if _DB_GPT_AVAILABLE:
    _logger.info("DB-GPT adapter configured")
else:
    _logger.debug("DB-GPT adapter not configured")
