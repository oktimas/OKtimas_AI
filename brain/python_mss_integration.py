"""python-mss integration for OKTIMAS.

python-mss (unverified) [41] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BoboTiG/python-mss

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYTHON_MSS_URL',)
_PYTHON_MSS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYTHON_MSS_ENDPOINT = _val
        break
_PYTHON_MSS_AVAILABLE = bool(_PYTHON_MSS_ENDPOINT)
_PYTHON_MSS_IMPORT_ERROR = None if _PYTHON_MSS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the python-mss adapter"
)


_logger = logging.getLogger("oktimas.python_mss")


def is_python_mss_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYTHON_MSS_AVAILABLE


def python_mss_memory_add(text: str, namespace: str = "python_mss") -> str:
    """Store a note in the OKTIMAS memory layer under the python-mss namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def python_mss_memory_search(query: str, namespace: str = "python_mss", k: int = 3) -> list:
    """Search OKTIMAS memory for python-mss notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def python_mss_get_info() -> dict:
    """Return python-mss integration info for discovery/registry."""
    return {
        "name": "python-mss",
        "repo": "https://github.com/BoboTiG/python-mss",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYTHON_MSS_AVAILABLE,
        "load_error": _PYTHON_MSS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_python_mss_available",
            "python_mss_memory_add",
            "python_mss_memory_search",
        ],
    }


__all__ = [
    "is_python_mss_available",
    "python_mss_memory_add",
    "python_mss_memory_search",
    "python_mss_get_info",
]

if _PYTHON_MSS_AVAILABLE:
    _logger.info("python-mss adapter configured")
else:
    _logger.debug("python-mss adapter not configured")
