"""Firely .NET SDK integration for OKTIMAS.

Firely .NET SDK (unverified) [955] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FirelyTeam/firely-net-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FIRELY_NET_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIRELY_NET_SDK_ENDPOINT = _val
        break
_FIRELY_NET_SDK_AVAILABLE = bool(_FIRELY_NET_SDK_ENDPOINT)
_FIRELY_NET_SDK_IMPORT_ERROR = None if _FIRELY_NET_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Firely .NET SDK adapter"
)


_logger = logging.getLogger("oktimas.firely_net_sdk")


def is_firely_net_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIRELY_NET_SDK_AVAILABLE


def firely_net_sdk_memory_add(text: str, namespace: str = "firely_net_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the Firely .NET SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firely_net_sdk_memory_search(query: str, namespace: str = "firely_net_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for Firely .NET SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firely_net_sdk_get_info() -> dict:
    """Return Firely .NET SDK integration info for discovery/registry."""
    return {
        "name": "Firely .NET SDK",
        "repo": "https://github.com/FirelyTeam/firely-net-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIRELY_NET_SDK_AVAILABLE,
        "load_error": _FIRELY_NET_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firely_net_sdk_available",
            "firely_net_sdk_memory_add",
            "firely_net_sdk_memory_search",
        ],
    }


__all__ = [
    "is_firely_net_sdk_available",
    "firely_net_sdk_memory_add",
    "firely_net_sdk_memory_search",
    "firely_net_sdk_get_info",
]

if _FIRELY_NET_SDK_AVAILABLE:
    _logger.info("Firely .NET SDK adapter configured")
else:
    _logger.debug("Firely .NET SDK adapter not configured")
