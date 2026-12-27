"""amazing-qr integration for OKTIMAS.

amazing-qr (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/x-hw/amazing-qr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMAZING_QR_URL',)
_AMAZING_QR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMAZING_QR_ENDPOINT = _val
        break
_AMAZING_QR_AVAILABLE = bool(_AMAZING_QR_ENDPOINT)
_AMAZING_QR_IMPORT_ERROR = None if _AMAZING_QR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the amazing-qr adapter"
)


_logger = logging.getLogger("oktimas.amazing_qr")


def is_amazing_qr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMAZING_QR_AVAILABLE


def amazing_qr_memory_add(text: str, namespace: str = "amazing_qr") -> str:
    """Store a note in the OKTIMAS memory layer under the amazing-qr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amazing_qr_memory_search(query: str, namespace: str = "amazing_qr", k: int = 3) -> list:
    """Search OKTIMAS memory for amazing-qr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amazing_qr_get_info() -> dict:
    """Return amazing-qr integration info for discovery/registry."""
    return {
        "name": "amazing-qr",
        "repo": "https://github.com/x-hw/amazing-qr",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMAZING_QR_AVAILABLE,
        "load_error": _AMAZING_QR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amazing_qr_available",
            "amazing_qr_memory_add",
            "amazing_qr_memory_search",
        ],
    }


__all__ = [
    "is_amazing_qr_available",
    "amazing_qr_memory_add",
    "amazing_qr_memory_search",
    "amazing_qr_get_info",
]

if _AMAZING_QR_AVAILABLE:
    _logger.info("amazing-qr adapter configured")
else:
    _logger.debug("amazing-qr adapter not configured")
