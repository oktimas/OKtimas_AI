"""harness-sdk integration for OKTIMAS.

harness-sdk (Apache-2.0) [43] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/strands-agents/harness-sdk

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HARNESS_SDK_URL',)
_HARNESS_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HARNESS_SDK_ENDPOINT = _val
        break
_HARNESS_SDK_AVAILABLE = bool(_HARNESS_SDK_ENDPOINT)
_HARNESS_SDK_IMPORT_ERROR = None if _HARNESS_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the harness-sdk adapter"
)


_logger = logging.getLogger("oktimas.harness_sdk")


def is_harness_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HARNESS_SDK_AVAILABLE


def harness_sdk_memory_add(text: str, namespace: str = "harness_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the harness-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def harness_sdk_memory_search(query: str, namespace: str = "harness_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for harness-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def harness_sdk_get_info() -> dict:
    """Return harness-sdk integration info for discovery/registry."""
    return {
        "name": "harness-sdk",
        "repo": "https://github.com/strands-agents/harness-sdk",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HARNESS_SDK_AVAILABLE,
        "load_error": _HARNESS_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_harness_sdk_available",
            "harness_sdk_memory_add",
            "harness_sdk_memory_search",
        ],
    }


__all__ = [
    "is_harness_sdk_available",
    "harness_sdk_memory_add",
    "harness_sdk_memory_search",
    "harness_sdk_get_info",
]

if _HARNESS_SDK_AVAILABLE:
    _logger.info("harness-sdk adapter configured")
else:
    _logger.debug("harness-sdk adapter not configured")
