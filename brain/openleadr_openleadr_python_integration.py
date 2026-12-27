"""OpenLEADR/openleadr-python integration for OKTIMAS.

OpenLEADR/openleadr-python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenLEADR/openleadr-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENLEADR_OPENLEADR_PYTHON_URL',)
_OPENLEADR_OPENLEADR_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENLEADR_OPENLEADR_PYTHON_ENDPOINT = _val
        break
_OPENLEADR_OPENLEADR_PYTHON_AVAILABLE = bool(_OPENLEADR_OPENLEADR_PYTHON_ENDPOINT)
_OPENLEADR_OPENLEADR_PYTHON_IMPORT_ERROR = None if _OPENLEADR_OPENLEADR_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenLEADR/openleadr-python adapter"
)


_logger = logging.getLogger("oktimas.openleadr_openleadr_python")


def is_openleadr_openleadr_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENLEADR_OPENLEADR_PYTHON_AVAILABLE


def openleadr_openleadr_python_memory_add(text: str, namespace: str = "openleadr_openleadr_python") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenLEADR/openleadr-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openleadr_openleadr_python_memory_search(query: str, namespace: str = "openleadr_openleadr_python", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenLEADR/openleadr-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openleadr_openleadr_python_get_info() -> dict:
    """Return OpenLEADR/openleadr-python integration info for discovery/registry."""
    return {
        "name": "OpenLEADR/openleadr-python",
        "repo": "https://github.com/OpenLEADR/openleadr-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENLEADR_OPENLEADR_PYTHON_AVAILABLE,
        "load_error": _OPENLEADR_OPENLEADR_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openleadr_openleadr_python_available",
            "openleadr_openleadr_python_memory_add",
            "openleadr_openleadr_python_memory_search",
        ],
    }


__all__ = [
    "is_openleadr_openleadr_python_available",
    "openleadr_openleadr_python_memory_add",
    "openleadr_openleadr_python_memory_search",
    "openleadr_openleadr_python_get_info",
]

if _OPENLEADR_OPENLEADR_PYTHON_AVAILABLE:
    _logger.info("OpenLEADR/openleadr-python adapter configured")
else:
    _logger.debug("OpenLEADR/openleadr-python adapter not configured")
