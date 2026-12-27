"""RVC integration for OKTIMAS.

RVC (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rvc-project/retrieval-based-voice-conversion-webui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RVC_URL',)
_RVC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RVC_ENDPOINT = _val
        break
_RVC_AVAILABLE = bool(_RVC_ENDPOINT)
_RVC_IMPORT_ERROR = None if _RVC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RVC adapter"
)


_logger = logging.getLogger("oktimas.rvc")


def is_rvc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RVC_AVAILABLE


def rvc_memory_add(text: str, namespace: str = "rvc") -> str:
    """Store a note in the OKTIMAS memory layer under the RVC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rvc_memory_search(query: str, namespace: str = "rvc", k: int = 3) -> list:
    """Search OKTIMAS memory for RVC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rvc_get_info() -> dict:
    """Return RVC integration info for discovery/registry."""
    return {
        "name": "RVC",
        "repo": "https://github.com/rvc-project/retrieval-based-voice-conversion-webui",
        "license": "unverified",
        "kind": "adapter",
        "available": _RVC_AVAILABLE,
        "load_error": _RVC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rvc_available",
            "rvc_memory_add",
            "rvc_memory_search",
        ],
    }


__all__ = [
    "is_rvc_available",
    "rvc_memory_add",
    "rvc_memory_search",
    "rvc_get_info",
]

if _RVC_AVAILABLE:
    _logger.info("RVC adapter configured")
else:
    _logger.debug("RVC adapter not configured")
