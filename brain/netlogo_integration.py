"""NetLogo integration for OKTIMAS.

NetLogo (unverified) [361] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NetLogo/NetLogo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NETLOGO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETLOGO_ENDPOINT = _val
        break
_NETLOGO_AVAILABLE = bool(_NETLOGO_ENDPOINT)
_NETLOGO_IMPORT_ERROR = None if _NETLOGO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NetLogo adapter"
)


_logger = logging.getLogger("oktimas.netlogo")


def is_netlogo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETLOGO_AVAILABLE


def netlogo_memory_add(text: str, namespace: str = "netlogo") -> str:
    """Store a note in the OKTIMAS memory layer under the NetLogo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netlogo_memory_search(query: str, namespace: str = "netlogo", k: int = 3) -> list:
    """Search OKTIMAS memory for NetLogo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netlogo_get_info() -> dict:
    """Return NetLogo integration info for discovery/registry."""
    return {
        "name": "NetLogo",
        "repo": "https://github.com/NetLogo/NetLogo",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETLOGO_AVAILABLE,
        "load_error": _NETLOGO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_netlogo_available",
            "netlogo_memory_add",
            "netlogo_memory_search",
        ],
    }


__all__ = [
    "is_netlogo_available",
    "netlogo_memory_add",
    "netlogo_memory_search",
    "netlogo_get_info",
]

if _NETLOGO_AVAILABLE:
    _logger.info("NetLogo adapter configured")
else:
    _logger.debug("NetLogo adapter not configured")
