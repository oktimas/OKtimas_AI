"""anthropics/anthropic-sdk-python integration for OKTIMAS.

anthropics/anthropic-sdk-python (Apache-2.0) [1080] — optional Python package bridge with OKTIMAS memory.
https://github.com/anthropics/anthropic-sdk-python

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ANTHROPIC_SDK_PYTHON_AVAILABLE = False
_ANTHROPIC_SDK_PYTHON_IMPORT_ERROR = None
try:
    import anthropic  # type: ignore
    _ANTHROPIC_SDK_PYTHON_AVAILABLE = True
    _ANTHROPIC_SDK_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _ANTHROPIC_SDK_PYTHON_AVAILABLE = False
    _ANTHROPIC_SDK_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.anthropic_sdk_python")
_ENV_REQUIRED = ()


def is_anthropic_sdk_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ANTHROPIC_SDK_PYTHON_AVAILABLE


def anthropic_sdk_python_memory_add(text: str, namespace: str = "anthropic_sdk_python") -> str:
    """Store a note in the OKTIMAS memory layer under the anthropics/anthropic-sdk-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def anthropic_sdk_python_memory_search(query: str, namespace: str = "anthropic_sdk_python", k: int = 3) -> list:
    """Search OKTIMAS memory for anthropics/anthropic-sdk-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def anthropic_sdk_python_get_info() -> dict:
    """Return anthropics/anthropic-sdk-python integration info for discovery/registry."""
    info = {
        "name": "anthropics/anthropic-sdk-python",
        "repo": "https://github.com/anthropics/anthropic-sdk-python",
        "license": "Apache-2.0",
        "package": "anthropic",
        "available": _ANTHROPIC_SDK_PYTHON_AVAILABLE,
        "load_error": _ANTHROPIC_SDK_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_anthropic_sdk_python_available",
            "anthropic_sdk_python_memory_add",
            "anthropic_sdk_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_anthropic_sdk_python_available",
    "anthropic_sdk_python_memory_add",
    "anthropic_sdk_python_memory_search",
    "anthropic_sdk_python_get_info",
]

if _ANTHROPIC_SDK_PYTHON_AVAILABLE:
    _logger.info("anthropics/anthropic-sdk-python integration loaded")
else:
    _logger.debug("anthropics/anthropic-sdk-python not available - no-op bridge")
