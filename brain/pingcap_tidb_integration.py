"""tidb integration for OKTIMAS.

tidb (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pingcap/tidb

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PINGCAP_TIDB_URL',)
_PINGCAP_TIDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PINGCAP_TIDB_ENDPOINT = _val
        break
_PINGCAP_TIDB_AVAILABLE = bool(_PINGCAP_TIDB_ENDPOINT)
_PINGCAP_TIDB_IMPORT_ERROR = None if _PINGCAP_TIDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tidb adapter"
)


_logger = logging.getLogger("oktimas.pingcap_tidb")


def is_pingcap_tidb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PINGCAP_TIDB_AVAILABLE


def pingcap_tidb_memory_add(text: str, namespace: str = "pingcap_tidb") -> str:
    """Store a note in the OKTIMAS memory layer under the tidb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pingcap_tidb_memory_search(query: str, namespace: str = "pingcap_tidb", k: int = 3) -> list:
    """Search OKTIMAS memory for tidb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pingcap_tidb_get_info() -> dict:
    """Return tidb integration info for discovery/registry."""
    return {
        "name": "tidb",
        "repo": "https://github.com/pingcap/tidb",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _PINGCAP_TIDB_AVAILABLE,
        "load_error": _PINGCAP_TIDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pingcap_tidb_available",
            "pingcap_tidb_memory_add",
            "pingcap_tidb_memory_search",
        ],
    }


__all__ = [
    "is_pingcap_tidb_available",
    "pingcap_tidb_memory_add",
    "pingcap_tidb_memory_search",
    "pingcap_tidb_get_info",
]

if _PINGCAP_TIDB_AVAILABLE:
    _logger.info("tidb adapter configured")
else:
    _logger.debug("tidb adapter not configured")
