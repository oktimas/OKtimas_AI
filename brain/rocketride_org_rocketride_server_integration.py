"""rocketride-server integration for OKTIMAS.

rocketride-server (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rocketride-org/rocketride-server

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROCKETRIDE_ORG_ROCKETRIDE_SERVER_URL',)
_ROCKETRIDE_ORG_ROCKETRIDE_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROCKETRIDE_ORG_ROCKETRIDE_SERVER_ENDPOINT = _val
        break
_ROCKETRIDE_ORG_ROCKETRIDE_SERVER_AVAILABLE = bool(_ROCKETRIDE_ORG_ROCKETRIDE_SERVER_ENDPOINT)
_ROCKETRIDE_ORG_ROCKETRIDE_SERVER_IMPORT_ERROR = None if _ROCKETRIDE_ORG_ROCKETRIDE_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rocketride-server adapter"
)


_logger = logging.getLogger("oktimas.rocketride_org_rocketride_server")


def is_rocketride_org_rocketride_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROCKETRIDE_ORG_ROCKETRIDE_SERVER_AVAILABLE


def rocketride_org_rocketride_server_memory_add(text: str, namespace: str = "rocketride_org_rocketride_server") -> str:
    """Store a note in the OKTIMAS memory layer under the rocketride-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rocketride_org_rocketride_server_memory_search(query: str, namespace: str = "rocketride_org_rocketride_server", k: int = 3) -> list:
    """Search OKTIMAS memory for rocketride-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rocketride_org_rocketride_server_get_info() -> dict:
    """Return rocketride-server integration info for discovery/registry."""
    return {
        "name": "rocketride-server",
        "repo": "https://github.com/rocketride-org/rocketride-server",
        "license": "MIT",
        "kind": "adapter",
        "available": _ROCKETRIDE_ORG_ROCKETRIDE_SERVER_AVAILABLE,
        "load_error": _ROCKETRIDE_ORG_ROCKETRIDE_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rocketride_org_rocketride_server_available",
            "rocketride_org_rocketride_server_memory_add",
            "rocketride_org_rocketride_server_memory_search",
        ],
    }


__all__ = [
    "is_rocketride_org_rocketride_server_available",
    "rocketride_org_rocketride_server_memory_add",
    "rocketride_org_rocketride_server_memory_search",
    "rocketride_org_rocketride_server_get_info",
]

if _ROCKETRIDE_ORG_ROCKETRIDE_SERVER_AVAILABLE:
    _logger.info("rocketride-server adapter configured")
else:
    _logger.debug("rocketride-server adapter not configured")
