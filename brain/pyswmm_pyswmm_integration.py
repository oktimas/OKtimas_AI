"""pyswmm/pyswmm integration for OKTIMAS.

pyswmm/pyswmm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pyswmm/pyswmm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYSWMM_PYSWMM_URL',)
_PYSWMM_PYSWMM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYSWMM_PYSWMM_ENDPOINT = _val
        break
_PYSWMM_PYSWMM_AVAILABLE = bool(_PYSWMM_PYSWMM_ENDPOINT)
_PYSWMM_PYSWMM_IMPORT_ERROR = None if _PYSWMM_PYSWMM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pyswmm/pyswmm adapter"
)


_logger = logging.getLogger("oktimas.pyswmm_pyswmm")


def is_pyswmm_pyswmm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYSWMM_PYSWMM_AVAILABLE


def pyswmm_pyswmm_memory_add(text: str, namespace: str = "pyswmm_pyswmm") -> str:
    """Store a note in the OKTIMAS memory layer under the pyswmm/pyswmm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyswmm_pyswmm_memory_search(query: str, namespace: str = "pyswmm_pyswmm", k: int = 3) -> list:
    """Search OKTIMAS memory for pyswmm/pyswmm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyswmm_pyswmm_get_info() -> dict:
    """Return pyswmm/pyswmm integration info for discovery/registry."""
    return {
        "name": "pyswmm/pyswmm",
        "repo": "https://github.com/pyswmm/pyswmm",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYSWMM_PYSWMM_AVAILABLE,
        "load_error": _PYSWMM_PYSWMM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pyswmm_pyswmm_available",
            "pyswmm_pyswmm_memory_add",
            "pyswmm_pyswmm_memory_search",
        ],
    }


__all__ = [
    "is_pyswmm_pyswmm_available",
    "pyswmm_pyswmm_memory_add",
    "pyswmm_pyswmm_memory_search",
    "pyswmm_pyswmm_get_info",
]

if _PYSWMM_PYSWMM_AVAILABLE:
    _logger.info("pyswmm/pyswmm adapter configured")
else:
    _logger.debug("pyswmm/pyswmm adapter not configured")
