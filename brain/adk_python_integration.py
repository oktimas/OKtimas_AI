"""google-adk integration for OKTIMAS.

google-adk (Apache Software License) [1435] — optional Python package bridge with OKTIMAS memory.
https://github.com/google/adk-python

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ADK_PYTHON_AVAILABLE = False
_ADK_PYTHON_IMPORT_ERROR = None
try:
    import google_adk  # type: ignore
    _ADK_PYTHON_AVAILABLE = True
    _ADK_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _ADK_PYTHON_AVAILABLE = False
    _ADK_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.adk_python")
_ENV_REQUIRED = ()


def is_adk_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ADK_PYTHON_AVAILABLE


def adk_python_memory_add(text: str, namespace: str = "adk_python") -> str:
    """Store a note in the OKTIMAS memory layer under the google-adk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adk_python_memory_search(query: str, namespace: str = "adk_python", k: int = 3) -> list:
    """Search OKTIMAS memory for google-adk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adk_python_get_info() -> dict:
    """Return google-adk integration info for discovery/registry."""
    info = {
        "name": "google-adk",
        "repo": "https://github.com/google/adk-python",
        "license": "Apache Software License",
        "package": "google-adk",
        "available": _ADK_PYTHON_AVAILABLE,
        "load_error": _ADK_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_adk_python_available",
            "adk_python_memory_add",
            "adk_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_adk_python_available",
    "adk_python_memory_add",
    "adk_python_memory_search",
    "adk_python_get_info",
]

if _ADK_PYTHON_AVAILABLE:
    _logger.info("google-adk integration loaded")
else:
    _logger.debug("google-adk not available - no-op bridge")
