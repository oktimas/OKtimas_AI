"""Neuromem-sdk integration for OKTIMAS.

Neuromem-sdk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Vk-thug/neuromem-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEUROMEM_SDK_URL',)
_NEUROMEM_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEUROMEM_SDK_ENDPOINT = _val
        break
_NEUROMEM_SDK_AVAILABLE = bool(_NEUROMEM_SDK_ENDPOINT)
_NEUROMEM_SDK_IMPORT_ERROR = None if _NEUROMEM_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Neuromem-sdk adapter"
)


_logger = logging.getLogger("oktimas.neuromem_sdk")


def is_neuromem_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEUROMEM_SDK_AVAILABLE


def neuromem_sdk_memory_add(text: str, namespace: str = "neuromem_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the Neuromem-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neuromem_sdk_memory_search(query: str, namespace: str = "neuromem_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for Neuromem-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neuromem_sdk_get_info() -> dict:
    """Return Neuromem-sdk integration info for discovery/registry."""
    return {
        "name": "Neuromem-sdk",
        "repo": "https://github.com/Vk-thug/neuromem-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEUROMEM_SDK_AVAILABLE,
        "load_error": _NEUROMEM_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_neuromem_sdk_available",
            "neuromem_sdk_memory_add",
            "neuromem_sdk_memory_search",
        ],
    }


__all__ = [
    "is_neuromem_sdk_available",
    "neuromem_sdk_memory_add",
    "neuromem_sdk_memory_search",
    "neuromem_sdk_get_info",
]

if _NEUROMEM_SDK_AVAILABLE:
    _logger.info("Neuromem-sdk adapter configured")
else:
    _logger.debug("Neuromem-sdk adapter not configured")
