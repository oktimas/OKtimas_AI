"""square/square-python-sdk integration for OKTIMAS.

square/square-python-sdk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/square/square-python-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SQUARE_SQUARE_PYTHON_SDK_URL',)
_SQUARE_SQUARE_PYTHON_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SQUARE_SQUARE_PYTHON_SDK_ENDPOINT = _val
        break
_SQUARE_SQUARE_PYTHON_SDK_AVAILABLE = bool(_SQUARE_SQUARE_PYTHON_SDK_ENDPOINT)
_SQUARE_SQUARE_PYTHON_SDK_IMPORT_ERROR = None if _SQUARE_SQUARE_PYTHON_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the square/square-python-sdk adapter"
)


_logger = logging.getLogger("oktimas.square_square_python_sdk")


def is_square_square_python_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SQUARE_SQUARE_PYTHON_SDK_AVAILABLE


def square_square_python_sdk_memory_add(text: str, namespace: str = "square_square_python_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the square/square-python-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def square_square_python_sdk_memory_search(query: str, namespace: str = "square_square_python_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for square/square-python-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def square_square_python_sdk_get_info() -> dict:
    """Return square/square-python-sdk integration info for discovery/registry."""
    return {
        "name": "square/square-python-sdk",
        "repo": "https://github.com/square/square-python-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _SQUARE_SQUARE_PYTHON_SDK_AVAILABLE,
        "load_error": _SQUARE_SQUARE_PYTHON_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_square_square_python_sdk_available",
            "square_square_python_sdk_memory_add",
            "square_square_python_sdk_memory_search",
        ],
    }


__all__ = [
    "is_square_square_python_sdk_available",
    "square_square_python_sdk_memory_add",
    "square_square_python_sdk_memory_search",
    "square_square_python_sdk_get_info",
]

if _SQUARE_SQUARE_PYTHON_SDK_AVAILABLE:
    _logger.info("square/square-python-sdk adapter configured")
else:
    _logger.debug("square/square-python-sdk adapter not configured")
