"""Pion WebRTC integration for OKTIMAS.

Pion WebRTC (unverified) [128] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pion/webrtc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PION_WEBRTC_URL',)
_PION_WEBRTC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PION_WEBRTC_ENDPOINT = _val
        break
_PION_WEBRTC_AVAILABLE = bool(_PION_WEBRTC_ENDPOINT)
_PION_WEBRTC_IMPORT_ERROR = None if _PION_WEBRTC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Pion WebRTC adapter"
)


_logger = logging.getLogger("oktimas.pion_webrtc")


def is_pion_webrtc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PION_WEBRTC_AVAILABLE


def pion_webrtc_memory_add(text: str, namespace: str = "pion_webrtc") -> str:
    """Store a note in the OKTIMAS memory layer under the Pion WebRTC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pion_webrtc_memory_search(query: str, namespace: str = "pion_webrtc", k: int = 3) -> list:
    """Search OKTIMAS memory for Pion WebRTC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pion_webrtc_get_info() -> dict:
    """Return Pion WebRTC integration info for discovery/registry."""
    return {
        "name": "Pion WebRTC",
        "repo": "https://github.com/pion/webrtc",
        "license": "unverified",
        "kind": "adapter",
        "available": _PION_WEBRTC_AVAILABLE,
        "load_error": _PION_WEBRTC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pion_webrtc_available",
            "pion_webrtc_memory_add",
            "pion_webrtc_memory_search",
        ],
    }


__all__ = [
    "is_pion_webrtc_available",
    "pion_webrtc_memory_add",
    "pion_webrtc_memory_search",
    "pion_webrtc_get_info",
]

if _PION_WEBRTC_AVAILABLE:
    _logger.info("Pion WebRTC adapter configured")
else:
    _logger.debug("Pion WebRTC adapter not configured")
