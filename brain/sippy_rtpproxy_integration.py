"""sippy/rtpproxy integration for OKTIMAS.

sippy/rtpproxy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sippy/rtpproxy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIPPY_RTPPROXY_URL',)
_SIPPY_RTPPROXY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIPPY_RTPPROXY_ENDPOINT = _val
        break
_SIPPY_RTPPROXY_AVAILABLE = bool(_SIPPY_RTPPROXY_ENDPOINT)
_SIPPY_RTPPROXY_IMPORT_ERROR = None if _SIPPY_RTPPROXY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sippy/rtpproxy adapter"
)


_logger = logging.getLogger("oktimas.sippy_rtpproxy")


def is_sippy_rtpproxy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIPPY_RTPPROXY_AVAILABLE


def sippy_rtpproxy_memory_add(text: str, namespace: str = "sippy_rtpproxy") -> str:
    """Store a note in the OKTIMAS memory layer under the sippy/rtpproxy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sippy_rtpproxy_memory_search(query: str, namespace: str = "sippy_rtpproxy", k: int = 3) -> list:
    """Search OKTIMAS memory for sippy/rtpproxy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sippy_rtpproxy_get_info() -> dict:
    """Return sippy/rtpproxy integration info for discovery/registry."""
    return {
        "name": "sippy/rtpproxy",
        "repo": "https://github.com/sippy/rtpproxy",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIPPY_RTPPROXY_AVAILABLE,
        "load_error": _SIPPY_RTPPROXY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sippy_rtpproxy_available",
            "sippy_rtpproxy_memory_add",
            "sippy_rtpproxy_memory_search",
        ],
    }


__all__ = [
    "is_sippy_rtpproxy_available",
    "sippy_rtpproxy_memory_add",
    "sippy_rtpproxy_memory_search",
    "sippy_rtpproxy_get_info",
]

if _SIPPY_RTPPROXY_AVAILABLE:
    _logger.info("sippy/rtpproxy adapter configured")
else:
    _logger.debug("sippy/rtpproxy adapter not configured")
