"""sandbox-sdk integration for OKTIMAS.

sandbox-sdk (NOASSERTION) [143] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloudflare/sandbox-sdk

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SANDBOX_SDK_URL',)
_SANDBOX_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SANDBOX_SDK_ENDPOINT = _val
        break
_SANDBOX_SDK_AVAILABLE = bool(_SANDBOX_SDK_ENDPOINT)
_SANDBOX_SDK_IMPORT_ERROR = None if _SANDBOX_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sandbox-sdk adapter"
)


_logger = logging.getLogger("oktimas.sandbox_sdk")


def is_sandbox_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SANDBOX_SDK_AVAILABLE


def sandbox_sdk_memory_add(text: str, namespace: str = "sandbox_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the sandbox-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sandbox_sdk_memory_search(query: str, namespace: str = "sandbox_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for sandbox-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sandbox_sdk_get_info() -> dict:
    """Return sandbox-sdk integration info for discovery/registry."""
    return {
        "name": "sandbox-sdk",
        "repo": "https://github.com/cloudflare/sandbox-sdk",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _SANDBOX_SDK_AVAILABLE,
        "load_error": _SANDBOX_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sandbox_sdk_available",
            "sandbox_sdk_memory_add",
            "sandbox_sdk_memory_search",
        ],
    }


__all__ = [
    "is_sandbox_sdk_available",
    "sandbox_sdk_memory_add",
    "sandbox_sdk_memory_search",
    "sandbox_sdk_get_info",
]

if _SANDBOX_SDK_AVAILABLE:
    _logger.info("sandbox-sdk adapter configured")
else:
    _logger.debug("sandbox-sdk adapter not configured")
