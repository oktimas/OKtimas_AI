"""OpenAI Python integration for OKTIMAS.

OpenAI Python (Apache-2.0) [B102] — optional Python package bridge with OKTIMAS memory.
https://github.com/openai/openai-python

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENAI_PYTHON_AVAILABLE = False
_OPENAI_PYTHON_IMPORT_ERROR = None
try:
    import openai  # type: ignore
    _OPENAI_PYTHON_AVAILABLE = True
    _OPENAI_PYTHON_IMPORT_ERROR = None
except Exception as exc:
    _OPENAI_PYTHON_AVAILABLE = False
    _OPENAI_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openai_python")
_ENV_REQUIRED = ('OPENAI_API_KEY',)


def is_openai_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENAI_PYTHON_AVAILABLE


def openai_python_memory_add(text: str, namespace: str = "openai_python") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAI Python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openai_python_memory_search(query: str, namespace: str = "openai_python", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAI Python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openai_python_get_info() -> dict:
    """Return OpenAI Python integration info for discovery/registry."""
    info = {
        "name": "OpenAI Python",
        "repo": "https://github.com/openai/openai-python",
        "license": "Apache-2.0",
        "package": "openai",
        "available": _OPENAI_PYTHON_AVAILABLE,
        "load_error": _OPENAI_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_openai_python_available",
            "openai_python_memory_add",
            "openai_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openai_python_available",
    "openai_python_memory_add",
    "openai_python_memory_search",
    "openai_python_get_info",
]

if _OPENAI_PYTHON_AVAILABLE:
    _logger.info("OpenAI Python integration loaded")
else:
    _logger.debug("OpenAI Python not available - no-op bridge")
