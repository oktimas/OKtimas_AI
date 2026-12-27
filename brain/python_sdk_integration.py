"""python-sdk integration for OKTIMAS.

python-sdk (unverified) [1372] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/python-sdk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PYTHON_SDK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTHON_SDK_ENDPOINT = _val
        break
_PYTHON_SDK_AVAILABLE = bool(_PYTHON_SDK_ENDPOINT)
_PYTHON_SDK_IMPORT_ERROR = None if _PYTHON_SDK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the python-sdk adapter"
)


_logger = logging.getLogger("oktimas.python_sdk")


def is_python_sdk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTHON_SDK_AVAILABLE


def python_sdk_memory_add(text: str, namespace: str = "python_sdk") -> str:
    """Store a note in the OKTIMAS memory layer under the python-sdk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def python_sdk_memory_search(query: str, namespace: str = "python_sdk", k: int = 3) -> list:
    """Search OKTIMAS memory for python-sdk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def python_sdk_get_info() -> dict:
    """Return python-sdk integration info for discovery/registry."""
    return {
        "name": "python-sdk",
        "repo": "https://github.com/modelcontextprotocol/python-sdk",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYTHON_SDK_AVAILABLE,
        "load_error": _PYTHON_SDK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_python_sdk_available",
            "python_sdk_memory_add",
            "python_sdk_memory_search",
        ],
    }


__all__ = [
    "is_python_sdk_available",
    "python_sdk_memory_add",
    "python_sdk_memory_search",
    "python_sdk_get_info",
]

if _PYTHON_SDK_AVAILABLE:
    _logger.info("python-sdk adapter configured")
else:
    _logger.debug("python-sdk adapter not configured")
