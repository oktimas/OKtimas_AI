"""pyodide integration for OKTIMAS.

pyodide (unverified) [1413] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pyodide/pyodide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PYODIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYODIDE_ENDPOINT = _val
        break
_PYODIDE_AVAILABLE = bool(_PYODIDE_ENDPOINT)
_PYODIDE_IMPORT_ERROR = None if _PYODIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pyodide adapter"
)


_logger = logging.getLogger("oktimas.pyodide")


def is_pyodide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYODIDE_AVAILABLE


def pyodide_memory_add(text: str, namespace: str = "pyodide") -> str:
    """Store a note in the OKTIMAS memory layer under the pyodide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyodide_memory_search(query: str, namespace: str = "pyodide", k: int = 3) -> list:
    """Search OKTIMAS memory for pyodide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyodide_get_info() -> dict:
    """Return pyodide integration info for discovery/registry."""
    return {
        "name": "pyodide",
        "repo": "https://github.com/pyodide/pyodide",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYODIDE_AVAILABLE,
        "load_error": _PYODIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pyodide_available",
            "pyodide_memory_add",
            "pyodide_memory_search",
        ],
    }


__all__ = [
    "is_pyodide_available",
    "pyodide_memory_add",
    "pyodide_memory_search",
    "pyodide_get_info",
]

if _PYODIDE_AVAILABLE:
    _logger.info("pyodide adapter configured")
else:
    _logger.debug("pyodide adapter not configured")
