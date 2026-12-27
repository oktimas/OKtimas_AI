"""TEN Framework integration for OKTIMAS.

TEN Framework (unverified) [181] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TEN-framework/ten-framework

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TEN_FRAMEWORK_URL',)
_TEN_FRAMEWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEN_FRAMEWORK_ENDPOINT = _val
        break
_TEN_FRAMEWORK_AVAILABLE = bool(_TEN_FRAMEWORK_ENDPOINT)
_TEN_FRAMEWORK_IMPORT_ERROR = None if _TEN_FRAMEWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TEN Framework adapter"
)


_logger = logging.getLogger("oktimas.ten_framework")


def is_ten_framework_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEN_FRAMEWORK_AVAILABLE


def ten_framework_memory_add(text: str, namespace: str = "ten_framework") -> str:
    """Store a note in the OKTIMAS memory layer under the TEN Framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ten_framework_memory_search(query: str, namespace: str = "ten_framework", k: int = 3) -> list:
    """Search OKTIMAS memory for TEN Framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ten_framework_get_info() -> dict:
    """Return TEN Framework integration info for discovery/registry."""
    return {
        "name": "TEN Framework",
        "repo": "https://github.com/TEN-framework/ten-framework",
        "license": "unverified",
        "kind": "adapter",
        "available": _TEN_FRAMEWORK_AVAILABLE,
        "load_error": _TEN_FRAMEWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ten_framework_available",
            "ten_framework_memory_add",
            "ten_framework_memory_search",
        ],
    }


__all__ = [
    "is_ten_framework_available",
    "ten_framework_memory_add",
    "ten_framework_memory_search",
    "ten_framework_get_info",
]

if _TEN_FRAMEWORK_AVAILABLE:
    _logger.info("TEN Framework adapter configured")
else:
    _logger.debug("TEN Framework adapter not configured")
