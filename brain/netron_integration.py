"""netron integration for OKTIMAS.

netron (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lutzroeder/netron

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NETRON_URL',)
_NETRON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETRON_ENDPOINT = _val
        break
_NETRON_AVAILABLE = bool(_NETRON_ENDPOINT)
_NETRON_IMPORT_ERROR = None if _NETRON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the netron adapter"
)


_logger = logging.getLogger("oktimas.netron")


def is_netron_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETRON_AVAILABLE


def netron_memory_add(text: str, namespace: str = "netron") -> str:
    """Store a note in the OKTIMAS memory layer under the netron namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netron_memory_search(query: str, namespace: str = "netron", k: int = 3) -> list:
    """Search OKTIMAS memory for netron notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netron_get_info() -> dict:
    """Return netron integration info for discovery/registry."""
    return {
        "name": "netron",
        "repo": "https://github.com/lutzroeder/netron",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETRON_AVAILABLE,
        "load_error": _NETRON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_netron_available",
            "netron_memory_add",
            "netron_memory_search",
        ],
    }


__all__ = [
    "is_netron_available",
    "netron_memory_add",
    "netron_memory_search",
    "netron_get_info",
]

if _NETRON_AVAILABLE:
    _logger.info("netron adapter configured")
else:
    _logger.debug("netron adapter not configured")
