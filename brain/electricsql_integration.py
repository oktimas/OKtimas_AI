"""ElectricSQL integration for OKTIMAS.

ElectricSQL (unverified) [430] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neondatabase/electric

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELECTRICSQL_URL',)
_ELECTRICSQL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELECTRICSQL_ENDPOINT = _val
        break
_ELECTRICSQL_AVAILABLE = bool(_ELECTRICSQL_ENDPOINT)
_ELECTRICSQL_IMPORT_ERROR = None if _ELECTRICSQL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ElectricSQL adapter"
)


_logger = logging.getLogger("oktimas.electricsql")


def is_electricsql_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELECTRICSQL_AVAILABLE


def electricsql_memory_add(text: str, namespace: str = "electricsql") -> str:
    """Store a note in the OKTIMAS memory layer under the ElectricSQL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def electricsql_memory_search(query: str, namespace: str = "electricsql", k: int = 3) -> list:
    """Search OKTIMAS memory for ElectricSQL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def electricsql_get_info() -> dict:
    """Return ElectricSQL integration info for discovery/registry."""
    return {
        "name": "ElectricSQL",
        "repo": "https://github.com/neondatabase/electric",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELECTRICSQL_AVAILABLE,
        "load_error": _ELECTRICSQL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_electricsql_available",
            "electricsql_memory_add",
            "electricsql_memory_search",
        ],
    }


__all__ = [
    "is_electricsql_available",
    "electricsql_memory_add",
    "electricsql_memory_search",
    "electricsql_get_info",
]

if _ELECTRICSQL_AVAILABLE:
    _logger.info("ElectricSQL adapter configured")
else:
    _logger.debug("ElectricSQL adapter not configured")
