"""livekit/sip integration for OKTIMAS.

livekit/sip (unverified) [1067] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/livekit/sip

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SIP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIP_ENDPOINT = _val
        break
_SIP_AVAILABLE = bool(_SIP_ENDPOINT)
_SIP_IMPORT_ERROR = None if _SIP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the livekit/sip adapter"
)


_logger = logging.getLogger("oktimas.sip")


def is_sip_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIP_AVAILABLE


def sip_memory_add(text: str, namespace: str = "sip") -> str:
    """Store a note in the OKTIMAS memory layer under the livekit/sip namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sip_memory_search(query: str, namespace: str = "sip", k: int = 3) -> list:
    """Search OKTIMAS memory for livekit/sip notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sip_get_info() -> dict:
    """Return livekit/sip integration info for discovery/registry."""
    return {
        "name": "livekit/sip",
        "repo": "https://github.com/livekit/sip",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIP_AVAILABLE,
        "load_error": _SIP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sip_available",
            "sip_memory_add",
            "sip_memory_search",
        ],
    }


__all__ = [
    "is_sip_available",
    "sip_memory_add",
    "sip_memory_search",
    "sip_get_info",
]

if _SIP_AVAILABLE:
    _logger.info("livekit/sip adapter configured")
else:
    _logger.debug("livekit/sip adapter not configured")
