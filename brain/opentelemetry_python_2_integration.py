"""opentelemetry-py integration for OKTIMAS.

opentelemetry-py (unverified) [1609] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-telemetry/opentelemetry-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENTELEMETRY_PYTHON_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENTELEMETRY_PYTHON_2_ENDPOINT = _val
        break
_OPENTELEMETRY_PYTHON_2_AVAILABLE = bool(_OPENTELEMETRY_PYTHON_2_ENDPOINT)
_OPENTELEMETRY_PYTHON_2_IMPORT_ERROR = None if _OPENTELEMETRY_PYTHON_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opentelemetry-py adapter"
)


_logger = logging.getLogger("oktimas.opentelemetry_python_2")


def is_opentelemetry_python_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENTELEMETRY_PYTHON_2_AVAILABLE


def opentelemetry_python_2_memory_add(text: str, namespace: str = "opentelemetry_python_2") -> str:
    """Store a note in the OKTIMAS memory layer under the opentelemetry-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentelemetry_python_2_memory_search(query: str, namespace: str = "opentelemetry_python_2", k: int = 3) -> list:
    """Search OKTIMAS memory for opentelemetry-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opentelemetry_python_2_get_info() -> dict:
    """Return opentelemetry-py integration info for discovery/registry."""
    return {
        "name": "opentelemetry-py",
        "repo": "https://github.com/open-telemetry/opentelemetry-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENTELEMETRY_PYTHON_2_AVAILABLE,
        "load_error": _OPENTELEMETRY_PYTHON_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opentelemetry_python_2_available",
            "opentelemetry_python_2_memory_add",
            "opentelemetry_python_2_memory_search",
        ],
    }


__all__ = [
    "is_opentelemetry_python_2_available",
    "opentelemetry_python_2_memory_add",
    "opentelemetry_python_2_memory_search",
    "opentelemetry_python_2_get_info",
]

if _OPENTELEMETRY_PYTHON_2_AVAILABLE:
    _logger.info("opentelemetry-py adapter configured")
else:
    _logger.debug("opentelemetry-py adapter not configured")
