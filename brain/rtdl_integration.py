"""RTDL integration for OKTIMAS.

RTDL (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yandex-research/rtdl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RTDL_URL',)
_RTDL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RTDL_ENDPOINT = _val
        break
_RTDL_AVAILABLE = bool(_RTDL_ENDPOINT)
_RTDL_IMPORT_ERROR = None if _RTDL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RTDL adapter"
)


_logger = logging.getLogger("oktimas.rtdl")


def is_rtdl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RTDL_AVAILABLE


def rtdl_memory_add(text: str, namespace: str = "rtdl") -> str:
    """Store a note in the OKTIMAS memory layer under the RTDL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rtdl_memory_search(query: str, namespace: str = "rtdl", k: int = 3) -> list:
    """Search OKTIMAS memory for RTDL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rtdl_get_info() -> dict:
    """Return RTDL integration info for discovery/registry."""
    return {
        "name": "RTDL",
        "repo": "https://github.com/yandex-research/rtdl",
        "license": "unverified",
        "kind": "adapter",
        "available": _RTDL_AVAILABLE,
        "load_error": _RTDL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rtdl_available",
            "rtdl_memory_add",
            "rtdl_memory_search",
        ],
    }


__all__ = [
    "is_rtdl_available",
    "rtdl_memory_add",
    "rtdl_memory_search",
    "rtdl_get_info",
]

if _RTDL_AVAILABLE:
    _logger.info("RTDL adapter configured")
else:
    _logger.debug("RTDL adapter not configured")
