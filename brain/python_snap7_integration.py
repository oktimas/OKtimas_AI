"""python-snap7 integration for OKTIMAS.

python-snap7 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gijzelaerr/python-snap7

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYTHON_SNAP7_URL',)
_PYTHON_SNAP7_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTHON_SNAP7_ENDPOINT = _val
        break
_PYTHON_SNAP7_AVAILABLE = bool(_PYTHON_SNAP7_ENDPOINT)
_PYTHON_SNAP7_IMPORT_ERROR = None if _PYTHON_SNAP7_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the python-snap7 adapter"
)


_logger = logging.getLogger("oktimas.python_snap7")


def is_python_snap7_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTHON_SNAP7_AVAILABLE


def python_snap7_memory_add(text: str, namespace: str = "python_snap7") -> str:
    """Store a note in the OKTIMAS memory layer under the python-snap7 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def python_snap7_memory_search(query: str, namespace: str = "python_snap7", k: int = 3) -> list:
    """Search OKTIMAS memory for python-snap7 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def python_snap7_get_info() -> dict:
    """Return python-snap7 integration info for discovery/registry."""
    return {
        "name": "python-snap7",
        "repo": "https://github.com/gijzelaerr/python-snap7",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYTHON_SNAP7_AVAILABLE,
        "load_error": _PYTHON_SNAP7_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_python_snap7_available",
            "python_snap7_memory_add",
            "python_snap7_memory_search",
        ],
    }


__all__ = [
    "is_python_snap7_available",
    "python_snap7_memory_add",
    "python_snap7_memory_search",
    "python_snap7_get_info",
]

if _PYTHON_SNAP7_AVAILABLE:
    _logger.info("python-snap7 adapter configured")
else:
    _logger.debug("python-snap7 adapter not configured")
