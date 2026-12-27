"""Temporal Python SDK integration for OKTIMAS.

Temporal Python SDK (MIT License) [1139] — optional Python package bridge with OKTIMAS memory.
https://github.com/temporalio/sdk-python

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SDK_PYTHON_AVAILABLE = False
_SDK_PYTHON_IMPORT_ERROR = None
try:
    import temporalio  # type: ignore
    _SDK_PYTHON_AVAILABLE = True
    _SDK_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _SDK_PYTHON_AVAILABLE = False
    _SDK_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sdk_python")
_ENV_REQUIRED = ()


def is_sdk_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SDK_PYTHON_AVAILABLE


def sdk_python_memory_add(text: str, namespace: str = "sdk_python") -> str:
    """Store a note in the OKTIMAS memory layer under the Temporal Python SDK namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sdk_python_memory_search(query: str, namespace: str = "sdk_python", k: int = 3) -> list:
    """Search OKTIMAS memory for Temporal Python SDK notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sdk_python_get_info() -> dict:
    """Return Temporal Python SDK integration info for discovery/registry."""
    info = {
        "name": "Temporal Python SDK",
        "repo": "https://github.com/temporalio/sdk-python",
        "license": "MIT License",
        "package": "temporalio",
        "available": _SDK_PYTHON_AVAILABLE,
        "load_error": _SDK_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_sdk_python_available",
            "sdk_python_memory_add",
            "sdk_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sdk_python_available",
    "sdk_python_memory_add",
    "sdk_python_memory_search",
    "sdk_python_get_info",
]

if _SDK_PYTHON_AVAILABLE:
    _logger.info("Temporal Python SDK integration loaded")
else:
    _logger.debug("Temporal Python SDK not available - no-op bridge")
