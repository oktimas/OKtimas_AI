"""Redash integration for OKTIMAS.

BI dashboards and saved queries via API.
https://github.com/getredash/redash

License: BSD-2-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REDASH_BASE_URL',)
_REDASH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDASH_ENDPOINT = _val
        break
_REDASH_AVAILABLE = bool(_REDASH_ENDPOINT)
_REDASH_IMPORT_ERROR = None if _REDASH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Redash adapter"
)


_logger = logging.getLogger("oktimas.redash")


def is_redash_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDASH_AVAILABLE


def redash_memory_add(text: str, namespace: str = "redash") -> str:
    """Store a note in the OKTIMAS memory layer under the Redash namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def redash_memory_search(query: str, namespace: str = "redash", k: int = 3) -> list:
    """Search OKTIMAS memory for Redash notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def redash_get_info() -> dict:
    """Return Redash integration info for discovery/registry."""
    return {
        "name": "Redash",
        "repo": "https://github.com/getredash/redash",
        "license": "BSD-2-Clause",
        "kind": "adapter",
        "available": _REDASH_AVAILABLE,
        "load_error": _REDASH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_redash_available",
            "redash_memory_add",
            "redash_memory_search",
        ],
    }


__all__ = [
    "is_redash_available",
    "redash_memory_add",
    "redash_memory_search",
    "redash_get_info",
]

if _REDASH_AVAILABLE:
    _logger.info("Redash adapter configured")
else:
    _logger.debug("Redash adapter not configured")
