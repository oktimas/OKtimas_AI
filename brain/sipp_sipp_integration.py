"""SIPp/sipp integration for OKTIMAS.

SIPp/sipp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SIPp/sipp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIPP_SIPP_URL',)
_SIPP_SIPP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIPP_SIPP_ENDPOINT = _val
        break
_SIPP_SIPP_AVAILABLE = bool(_SIPP_SIPP_ENDPOINT)
_SIPP_SIPP_IMPORT_ERROR = None if _SIPP_SIPP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SIPp/sipp adapter"
)


_logger = logging.getLogger("oktimas.sipp_sipp")


def is_sipp_sipp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIPP_SIPP_AVAILABLE


def sipp_sipp_memory_add(text: str, namespace: str = "sipp_sipp") -> str:
    """Store a note in the OKTIMAS memory layer under the SIPp/sipp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sipp_sipp_memory_search(query: str, namespace: str = "sipp_sipp", k: int = 3) -> list:
    """Search OKTIMAS memory for SIPp/sipp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sipp_sipp_get_info() -> dict:
    """Return SIPp/sipp integration info for discovery/registry."""
    return {
        "name": "SIPp/sipp",
        "repo": "https://github.com/SIPp/sipp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIPP_SIPP_AVAILABLE,
        "load_error": _SIPP_SIPP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sipp_sipp_available",
            "sipp_sipp_memory_add",
            "sipp_sipp_memory_search",
        ],
    }


__all__ = [
    "is_sipp_sipp_available",
    "sipp_sipp_memory_add",
    "sipp_sipp_memory_search",
    "sipp_sipp_get_info",
]

if _SIPP_SIPP_AVAILABLE:
    _logger.info("SIPp/sipp adapter configured")
else:
    _logger.debug("SIPp/sipp adapter not configured")
