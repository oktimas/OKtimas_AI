"""PyAV integration for OKTIMAS.

PyAV (unverified) [138] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PyAV-Org/PyAV

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYAV_URL',)
_PYAV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYAV_ENDPOINT = _val
        break
_PYAV_AVAILABLE = bool(_PYAV_ENDPOINT)
_PYAV_IMPORT_ERROR = None if _PYAV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PyAV adapter"
)


_logger = logging.getLogger("oktimas.pyav")


def is_pyav_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYAV_AVAILABLE


def pyav_memory_add(text: str, namespace: str = "pyav") -> str:
    """Store a note in the OKTIMAS memory layer under the PyAV namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyav_memory_search(query: str, namespace: str = "pyav", k: int = 3) -> list:
    """Search OKTIMAS memory for PyAV notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyav_get_info() -> dict:
    """Return PyAV integration info for discovery/registry."""
    return {
        "name": "PyAV",
        "repo": "https://github.com/PyAV-Org/PyAV",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYAV_AVAILABLE,
        "load_error": _PYAV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pyav_available",
            "pyav_memory_add",
            "pyav_memory_search",
        ],
    }


__all__ = [
    "is_pyav_available",
    "pyav_memory_add",
    "pyav_memory_search",
    "pyav_get_info",
]

if _PYAV_AVAILABLE:
    _logger.info("PyAV adapter configured")
else:
    _logger.debug("PyAV adapter not configured")
