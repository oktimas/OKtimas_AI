"""ActivityWatch/aw-server integration for OKTIMAS.

ActivityWatch/aw-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ActivityWatch/aw-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACTIVITYWATCH_AW_SERVER_URL',)
_ACTIVITYWATCH_AW_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACTIVITYWATCH_AW_SERVER_ENDPOINT = _val
        break
_ACTIVITYWATCH_AW_SERVER_AVAILABLE = bool(_ACTIVITYWATCH_AW_SERVER_ENDPOINT)
_ACTIVITYWATCH_AW_SERVER_IMPORT_ERROR = None if _ACTIVITYWATCH_AW_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ActivityWatch/aw-server adapter"
)


_logger = logging.getLogger("oktimas.activitywatch_aw_server")


def is_activitywatch_aw_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACTIVITYWATCH_AW_SERVER_AVAILABLE


def activitywatch_aw_server_memory_add(text: str, namespace: str = "activitywatch_aw_server") -> str:
    """Store a note in the OKTIMAS memory layer under the ActivityWatch/aw-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def activitywatch_aw_server_memory_search(query: str, namespace: str = "activitywatch_aw_server", k: int = 3) -> list:
    """Search OKTIMAS memory for ActivityWatch/aw-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def activitywatch_aw_server_get_info() -> dict:
    """Return ActivityWatch/aw-server integration info for discovery/registry."""
    return {
        "name": "ActivityWatch/aw-server",
        "repo": "https://github.com/ActivityWatch/aw-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACTIVITYWATCH_AW_SERVER_AVAILABLE,
        "load_error": _ACTIVITYWATCH_AW_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_activitywatch_aw_server_available",
            "activitywatch_aw_server_memory_add",
            "activitywatch_aw_server_memory_search",
        ],
    }


__all__ = [
    "is_activitywatch_aw_server_available",
    "activitywatch_aw_server_memory_add",
    "activitywatch_aw_server_memory_search",
    "activitywatch_aw_server_get_info",
]

if _ACTIVITYWATCH_AW_SERVER_AVAILABLE:
    _logger.info("ActivityWatch/aw-server adapter configured")
else:
    _logger.debug("ActivityWatch/aw-server adapter not configured")
