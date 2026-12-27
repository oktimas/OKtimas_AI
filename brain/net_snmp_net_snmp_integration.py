"""net-snmp/net-snmp integration for OKTIMAS.

net-snmp/net-snmp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/net-snmp/net-snmp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NET_SNMP_NET_SNMP_URL',)
_NET_SNMP_NET_SNMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NET_SNMP_NET_SNMP_ENDPOINT = _val
        break
_NET_SNMP_NET_SNMP_AVAILABLE = bool(_NET_SNMP_NET_SNMP_ENDPOINT)
_NET_SNMP_NET_SNMP_IMPORT_ERROR = None if _NET_SNMP_NET_SNMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the net-snmp/net-snmp adapter"
)


_logger = logging.getLogger("oktimas.net_snmp_net_snmp")


def is_net_snmp_net_snmp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NET_SNMP_NET_SNMP_AVAILABLE


def net_snmp_net_snmp_memory_add(text: str, namespace: str = "net_snmp_net_snmp") -> str:
    """Store a note in the OKTIMAS memory layer under the net-snmp/net-snmp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def net_snmp_net_snmp_memory_search(query: str, namespace: str = "net_snmp_net_snmp", k: int = 3) -> list:
    """Search OKTIMAS memory for net-snmp/net-snmp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def net_snmp_net_snmp_get_info() -> dict:
    """Return net-snmp/net-snmp integration info for discovery/registry."""
    return {
        "name": "net-snmp/net-snmp",
        "repo": "https://github.com/net-snmp/net-snmp",
        "license": "unverified",
        "kind": "adapter",
        "available": _NET_SNMP_NET_SNMP_AVAILABLE,
        "load_error": _NET_SNMP_NET_SNMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_net_snmp_net_snmp_available",
            "net_snmp_net_snmp_memory_add",
            "net_snmp_net_snmp_memory_search",
        ],
    }


__all__ = [
    "is_net_snmp_net_snmp_available",
    "net_snmp_net_snmp_memory_add",
    "net_snmp_net_snmp_memory_search",
    "net_snmp_net_snmp_get_info",
]

if _NET_SNMP_NET_SNMP_AVAILABLE:
    _logger.info("net-snmp/net-snmp adapter configured")
else:
    _logger.debug("net-snmp/net-snmp adapter not configured")
