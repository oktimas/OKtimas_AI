"""netsampler/goflow2 integration for OKTIMAS.

netsampler/goflow2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/netsampler/goflow2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NETSAMPLER_GOFLOW2_URL',)
_NETSAMPLER_GOFLOW2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETSAMPLER_GOFLOW2_ENDPOINT = _val
        break
_NETSAMPLER_GOFLOW2_AVAILABLE = bool(_NETSAMPLER_GOFLOW2_ENDPOINT)
_NETSAMPLER_GOFLOW2_IMPORT_ERROR = None if _NETSAMPLER_GOFLOW2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the netsampler/goflow2 adapter"
)


_logger = logging.getLogger("oktimas.netsampler_goflow2")


def is_netsampler_goflow2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETSAMPLER_GOFLOW2_AVAILABLE


def netsampler_goflow2_memory_add(text: str, namespace: str = "netsampler_goflow2") -> str:
    """Store a note in the OKTIMAS memory layer under the netsampler/goflow2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def netsampler_goflow2_memory_search(query: str, namespace: str = "netsampler_goflow2", k: int = 3) -> list:
    """Search OKTIMAS memory for netsampler/goflow2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def netsampler_goflow2_get_info() -> dict:
    """Return netsampler/goflow2 integration info for discovery/registry."""
    return {
        "name": "netsampler/goflow2",
        "repo": "https://github.com/netsampler/goflow2",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETSAMPLER_GOFLOW2_AVAILABLE,
        "load_error": _NETSAMPLER_GOFLOW2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_netsampler_goflow2_available",
            "netsampler_goflow2_memory_add",
            "netsampler_goflow2_memory_search",
        ],
    }


__all__ = [
    "is_netsampler_goflow2_available",
    "netsampler_goflow2_memory_add",
    "netsampler_goflow2_memory_search",
    "netsampler_goflow2_get_info",
]

if _NETSAMPLER_GOFLOW2_AVAILABLE:
    _logger.info("netsampler/goflow2 adapter configured")
else:
    _logger.debug("netsampler/goflow2 adapter not configured")
