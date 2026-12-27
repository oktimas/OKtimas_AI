"""QuestDB integration for OKTIMAS.

QuestDB (Apache-2.0) [B270] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/questdb/questdb

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QUESTDB_URL',)
_QUESTDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QUESTDB_ENDPOINT = _val
        break
_QUESTDB_AVAILABLE = bool(_QUESTDB_ENDPOINT)
_QUESTDB_IMPORT_ERROR = None if _QUESTDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the QuestDB adapter"
)


_logger = logging.getLogger("oktimas.questdb")


def is_questdb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QUESTDB_AVAILABLE


def questdb_memory_add(text: str, namespace: str = "questdb") -> str:
    """Store a note in the OKTIMAS memory layer under the QuestDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def questdb_memory_search(query: str, namespace: str = "questdb", k: int = 3) -> list:
    """Search OKTIMAS memory for QuestDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def questdb_get_info() -> dict:
    """Return QuestDB integration info for discovery/registry."""
    return {
        "name": "QuestDB",
        "repo": "https://github.com/questdb/questdb",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _QUESTDB_AVAILABLE,
        "load_error": _QUESTDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_questdb_available",
            "questdb_memory_add",
            "questdb_memory_search",
        ],
    }


__all__ = [
    "is_questdb_available",
    "questdb_memory_add",
    "questdb_memory_search",
    "questdb_get_info",
]

if _QUESTDB_AVAILABLE:
    _logger.info("QuestDB adapter configured")
else:
    _logger.debug("QuestDB adapter not configured")
