"""algorithms-python integration for OKTIMAS.

algorithms-python (unverified) [1323] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheAlgorithms/Python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PYTHON_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTHON_2_ENDPOINT = _val
        break
_PYTHON_2_AVAILABLE = bool(_PYTHON_2_ENDPOINT)
_PYTHON_2_IMPORT_ERROR = None if _PYTHON_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the algorithms-python adapter"
)


_logger = logging.getLogger("oktimas.python_2")


def is_python_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTHON_2_AVAILABLE


def python_2_memory_add(text: str, namespace: str = "python_2") -> str:
    """Store a note in the OKTIMAS memory layer under the algorithms-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def python_2_memory_search(query: str, namespace: str = "python_2", k: int = 3) -> list:
    """Search OKTIMAS memory for algorithms-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def python_2_get_info() -> dict:
    """Return algorithms-python integration info for discovery/registry."""
    return {
        "name": "algorithms-python",
        "repo": "https://github.com/TheAlgorithms/Python",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYTHON_2_AVAILABLE,
        "load_error": _PYTHON_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_python_2_available",
            "python_2_memory_add",
            "python_2_memory_search",
        ],
    }


__all__ = [
    "is_python_2_available",
    "python_2_memory_add",
    "python_2_memory_search",
    "python_2_get_info",
]

if _PYTHON_2_AVAILABLE:
    _logger.info("algorithms-python adapter configured")
else:
    _logger.debug("algorithms-python adapter not configured")
