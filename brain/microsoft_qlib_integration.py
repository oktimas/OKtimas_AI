"""qlib integration for OKTIMAS.

qlib (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/qlib

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MICROSOFT_QLIB_URL',)
_MICROSOFT_QLIB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MICROSOFT_QLIB_ENDPOINT = _val
        break
_MICROSOFT_QLIB_AVAILABLE = bool(_MICROSOFT_QLIB_ENDPOINT)
_MICROSOFT_QLIB_IMPORT_ERROR = None if _MICROSOFT_QLIB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the qlib adapter"
)


_logger = logging.getLogger("oktimas.microsoft_qlib")


def is_microsoft_qlib_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MICROSOFT_QLIB_AVAILABLE


def microsoft_qlib_memory_add(text: str, namespace: str = "microsoft_qlib") -> str:
    """Store a note in the OKTIMAS memory layer under the qlib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def microsoft_qlib_memory_search(query: str, namespace: str = "microsoft_qlib", k: int = 3) -> list:
    """Search OKTIMAS memory for qlib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def microsoft_qlib_get_info() -> dict:
    """Return qlib integration info for discovery/registry."""
    return {
        "name": "qlib",
        "repo": "https://github.com/microsoft/qlib",
        "license": "MIT",
        "kind": "adapter",
        "available": _MICROSOFT_QLIB_AVAILABLE,
        "load_error": _MICROSOFT_QLIB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_microsoft_qlib_available",
            "microsoft_qlib_memory_add",
            "microsoft_qlib_memory_search",
        ],
    }


__all__ = [
    "is_microsoft_qlib_available",
    "microsoft_qlib_memory_add",
    "microsoft_qlib_memory_search",
    "microsoft_qlib_get_info",
]

if _MICROSOFT_QLIB_AVAILABLE:
    _logger.info("qlib adapter configured")
else:
    _logger.debug("qlib adapter not configured")
