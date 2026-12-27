"""xeokit integration for OKTIMAS.

xeokit (unverified) [873] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xeokit/xeokit-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_XEOKIT_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XEOKIT_SDK_ENDPOINT = _val
        break
_XEOKIT_SDK_AVAILABLE = bool(_XEOKIT_SDK_ENDPOINT)
_XEOKIT_SDK_IMPORT_ERROR = None if _XEOKIT_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xeokit adapter"
)


_logger = logging.getLogger("oktimas.xeokit_sdk")


def is_xeokit_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XEOKIT_SDK_AVAILABLE


def xeokit_sdk_memory_add(text: str, namespace: str = "xeokit_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the xeokit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xeokit_sdk_memory_search(query: str, namespace: str = "xeokit_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for xeokit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xeokit_sdk_get_info() -> dict:
    """Return xeokit integration info for discovery/registry."""
    return {
        "name": "xeokit",
        "repo": "https://github.com/xeokit/xeokit-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _XEOKIT_SDK_AVAILABLE,
        "load_error": _XEOKIT_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xeokit_sdk_available",
            "xeokit_sdk_memory_add",
            "xeokit_sdk_memory_search",
        ],
    }


__all__ = [
    "is_xeokit_sdk_available",
    "xeokit_sdk_memory_add",
    "xeokit_sdk_memory_search",
    "xeokit_sdk_get_info",
]

if _XEOKIT_SDK_AVAILABLE:
    _logger.info("xeokit adapter configured")
else:
    _logger.debug("xeokit adapter not configured")
