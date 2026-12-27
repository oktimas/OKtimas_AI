"""KasmVNC integration for OKTIMAS.

KasmVNC (unverified) [58] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kasmtech/KasmVNC

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KASMVNC_URL',)
_KASMVNC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KASMVNC_ENDPOINT = _val
        break
_KASMVNC_AVAILABLE = bool(_KASMVNC_ENDPOINT)
_KASMVNC_IMPORT_ERROR = None if _KASMVNC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KasmVNC adapter"
)


_logger = logging.getLogger("oktimas.kasmvnc")


def is_kasmvnc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KASMVNC_AVAILABLE


def kasmvnc_memory_add(text: str, namespace: str = "kasmvnc") -> str:
    """Store a note in the OKTIMAS memory layer under the KasmVNC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kasmvnc_memory_search(query: str, namespace: str = "kasmvnc", k: int = 3) -> list:
    """Search OKTIMAS memory for KasmVNC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kasmvnc_get_info() -> dict:
    """Return KasmVNC integration info for discovery/registry."""
    return {
        "name": "KasmVNC",
        "repo": "https://github.com/kasmtech/KasmVNC",
        "license": "unverified",
        "kind": "adapter",
        "available": _KASMVNC_AVAILABLE,
        "load_error": _KASMVNC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kasmvnc_available",
            "kasmvnc_memory_add",
            "kasmvnc_memory_search",
        ],
    }


__all__ = [
    "is_kasmvnc_available",
    "kasmvnc_memory_add",
    "kasmvnc_memory_search",
    "kasmvnc_get_info",
]

if _KASMVNC_AVAILABLE:
    _logger.info("KasmVNC adapter configured")
else:
    _logger.debug("KasmVNC adapter not configured")
