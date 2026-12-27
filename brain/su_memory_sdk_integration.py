"""su-memory-sdk integration for OKTIMAS.

su-memory-sdk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/su-memory/su-memory-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SU_MEMORY_SDK_URL',)
_SU_MEMORY_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SU_MEMORY_SDK_ENDPOINT = _val
        break
_SU_MEMORY_SDK_AVAILABLE = bool(_SU_MEMORY_SDK_ENDPOINT)
_SU_MEMORY_SDK_IMPORT_ERROR = None if _SU_MEMORY_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the su-memory-sdk adapter"
)


_logger = logging.getLogger("oktimas.su_memory_sdk")


def is_su_memory_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SU_MEMORY_SDK_AVAILABLE


def su_memory_sdk_memory_add(text: str, namespace: str = "su_memory_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the su-memory-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def su_memory_sdk_memory_search(query: str, namespace: str = "su_memory_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for su-memory-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def su_memory_sdk_get_info() -> dict:
    """Return su-memory-sdk integration info for discovery/registry."""
    return {
        "name": "su-memory-sdk",
        "repo": "https://github.com/su-memory/su-memory-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _SU_MEMORY_SDK_AVAILABLE,
        "load_error": _SU_MEMORY_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_su_memory_sdk_available",
            "su_memory_sdk_memory_add",
            "su_memory_sdk_memory_search",
        ],
    }


__all__ = [
    "is_su_memory_sdk_available",
    "su_memory_sdk_memory_add",
    "su_memory_sdk_memory_search",
    "su_memory_sdk_get_info",
]

if _SU_MEMORY_SDK_AVAILABLE:
    _logger.info("su-memory-sdk adapter configured")
else:
    _logger.debug("su-memory-sdk adapter not configured")
