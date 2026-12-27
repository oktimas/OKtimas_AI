"""netket/netket integration for OKTIMAS.

netket/netket (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/netket/netket

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NETKET_NETKET_URL',)
_NETKET_NETKET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETKET_NETKET_ENDPOINT = _val
        break
_NETKET_NETKET_AVAILABLE = bool(_NETKET_NETKET_ENDPOINT)
_NETKET_NETKET_IMPORT_ERROR = None if _NETKET_NETKET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the netket/netket adapter"
)


_logger = logging.getLogger("oktimas.netket_netket")


def is_netket_netket_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETKET_NETKET_AVAILABLE


def netket_netket_memory_add(text: str, namespace: str = "netket_netket") -> str:
    """Store a note in the OKTIMAS memory layer under the netket/netket namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netket_netket_memory_search(query: str, namespace: str = "netket_netket", k: int = 3) -> list:
    """Search OKTIMAS memory for netket/netket notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netket_netket_get_info() -> dict:
    """Return netket/netket integration info for discovery/registry."""
    return {
        "name": "netket/netket",
        "repo": "https://github.com/netket/netket",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETKET_NETKET_AVAILABLE,
        "load_error": _NETKET_NETKET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_netket_netket_available",
            "netket_netket_memory_add",
            "netket_netket_memory_search",
        ],
    }


__all__ = [
    "is_netket_netket_available",
    "netket_netket_memory_add",
    "netket_netket_memory_search",
    "netket_netket_get_info",
]

if _NETKET_NETKET_AVAILABLE:
    _logger.info("netket/netket adapter configured")
else:
    _logger.debug("netket/netket adapter not configured")
