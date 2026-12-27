"""SQLCoder integration for OKTIMAS.

SQLCoder (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/defog-ai/sqlcoder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SQLCODER_URL',)
_SQLCODER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SQLCODER_ENDPOINT = _val
        break
_SQLCODER_AVAILABLE = bool(_SQLCODER_ENDPOINT)
_SQLCODER_IMPORT_ERROR = None if _SQLCODER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SQLCoder adapter"
)


_logger = logging.getLogger("oktimas.sqlcoder")


def is_sqlcoder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SQLCODER_AVAILABLE


def sqlcoder_memory_add(text: str, namespace: str = "sqlcoder") -> str:
    """Store a note in the OKTIMAS memory layer under the SQLCoder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sqlcoder_memory_search(query: str, namespace: str = "sqlcoder", k: int = 3) -> list:
    """Search OKTIMAS memory for SQLCoder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sqlcoder_get_info() -> dict:
    """Return SQLCoder integration info for discovery/registry."""
    return {
        "name": "SQLCoder",
        "repo": "https://github.com/defog-ai/sqlcoder",
        "license": "unverified",
        "kind": "adapter",
        "available": _SQLCODER_AVAILABLE,
        "load_error": _SQLCODER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sqlcoder_available",
            "sqlcoder_memory_add",
            "sqlcoder_memory_search",
        ],
    }


__all__ = [
    "is_sqlcoder_available",
    "sqlcoder_memory_add",
    "sqlcoder_memory_search",
    "sqlcoder_get_info",
]

if _SQLCODER_AVAILABLE:
    _logger.info("SQLCoder adapter configured")
else:
    _logger.debug("SQLCoder adapter not configured")
