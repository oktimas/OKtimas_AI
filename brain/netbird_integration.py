"""NetBird integration for OKTIMAS.

NetBird (unverified) [268] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/netbirdio/netbird

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NETBIRD_URL',)
_NETBIRD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETBIRD_ENDPOINT = _val
        break
_NETBIRD_AVAILABLE = bool(_NETBIRD_ENDPOINT)
_NETBIRD_IMPORT_ERROR = None if _NETBIRD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NetBird adapter"
)


_logger = logging.getLogger("oktimas.netbird")


def is_netbird_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETBIRD_AVAILABLE


def netbird_memory_add(text: str, namespace: str = "netbird") -> str:
    """Store a note in the OKTIMAS memory layer under the NetBird namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netbird_memory_search(query: str, namespace: str = "netbird", k: int = 3) -> list:
    """Search OKTIMAS memory for NetBird notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netbird_get_info() -> dict:
    """Return NetBird integration info for discovery/registry."""
    return {
        "name": "NetBird",
        "repo": "https://github.com/netbirdio/netbird",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETBIRD_AVAILABLE,
        "load_error": _NETBIRD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_netbird_available",
            "netbird_memory_add",
            "netbird_memory_search",
        ],
    }


__all__ = [
    "is_netbird_available",
    "netbird_memory_add",
    "netbird_memory_search",
    "netbird_get_info",
]

if _NETBIRD_AVAILABLE:
    _logger.info("NetBird adapter configured")
else:
    _logger.debug("NetBird adapter not configured")
