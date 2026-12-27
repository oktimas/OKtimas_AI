"""FreeOpcUa/python-opcua integration for OKTIMAS.

FreeOpcUa/python-opcua (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/freeopcua/python-opcua

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREEOPCUA_PYTHON_OPCUA_URL',)
_FREEOPCUA_PYTHON_OPCUA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREEOPCUA_PYTHON_OPCUA_ENDPOINT = _val
        break
_FREEOPCUA_PYTHON_OPCUA_AVAILABLE = bool(_FREEOPCUA_PYTHON_OPCUA_ENDPOINT)
_FREEOPCUA_PYTHON_OPCUA_IMPORT_ERROR = None if _FREEOPCUA_PYTHON_OPCUA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FreeOpcUa/python-opcua adapter"
)


_logger = logging.getLogger("oktimas.freeopcua_python_opcua")


def is_freeopcua_python_opcua_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREEOPCUA_PYTHON_OPCUA_AVAILABLE


def freeopcua_python_opcua_memory_add(text: str, namespace: str = "freeopcua_python_opcua") -> str:
    """Store a note in the OKTIMAS memory layer under the FreeOpcUa/python-opcua namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freeopcua_python_opcua_memory_search(query: str, namespace: str = "freeopcua_python_opcua", k: int = 3) -> list:
    """Search OKTIMAS memory for FreeOpcUa/python-opcua notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freeopcua_python_opcua_get_info() -> dict:
    """Return FreeOpcUa/python-opcua integration info for discovery/registry."""
    return {
        "name": "FreeOpcUa/python-opcua",
        "repo": "https://github.com/freeopcua/python-opcua",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREEOPCUA_PYTHON_OPCUA_AVAILABLE,
        "load_error": _FREEOPCUA_PYTHON_OPCUA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freeopcua_python_opcua_available",
            "freeopcua_python_opcua_memory_add",
            "freeopcua_python_opcua_memory_search",
        ],
    }


__all__ = [
    "is_freeopcua_python_opcua_available",
    "freeopcua_python_opcua_memory_add",
    "freeopcua_python_opcua_memory_search",
    "freeopcua_python_opcua_get_info",
]

if _FREEOPCUA_PYTHON_OPCUA_AVAILABLE:
    _logger.info("FreeOpcUa/python-opcua adapter configured")
else:
    _logger.debug("FreeOpcUa/python-opcua adapter not configured")
