"""pyrocko/pyrocko integration for OKTIMAS.

pyrocko/pyrocko (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pyrocko/pyrocko

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYROCKO_PYROCKO_URL',)
_PYROCKO_PYROCKO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYROCKO_PYROCKO_ENDPOINT = _val
        break
_PYROCKO_PYROCKO_AVAILABLE = bool(_PYROCKO_PYROCKO_ENDPOINT)
_PYROCKO_PYROCKO_IMPORT_ERROR = None if _PYROCKO_PYROCKO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pyrocko/pyrocko adapter"
)


_logger = logging.getLogger("oktimas.pyrocko_pyrocko")


def is_pyrocko_pyrocko_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYROCKO_PYROCKO_AVAILABLE


def pyrocko_pyrocko_memory_add(text: str, namespace: str = "pyrocko_pyrocko") -> str:
    """Store a note in the OKTIMAS memory layer under the pyrocko/pyrocko namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyrocko_pyrocko_memory_search(query: str, namespace: str = "pyrocko_pyrocko", k: int = 3) -> list:
    """Search OKTIMAS memory for pyrocko/pyrocko notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyrocko_pyrocko_get_info() -> dict:
    """Return pyrocko/pyrocko integration info for discovery/registry."""
    return {
        "name": "pyrocko/pyrocko",
        "repo": "https://github.com/pyrocko/pyrocko",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYROCKO_PYROCKO_AVAILABLE,
        "load_error": _PYROCKO_PYROCKO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pyrocko_pyrocko_available",
            "pyrocko_pyrocko_memory_add",
            "pyrocko_pyrocko_memory_search",
        ],
    }


__all__ = [
    "is_pyrocko_pyrocko_available",
    "pyrocko_pyrocko_memory_add",
    "pyrocko_pyrocko_memory_search",
    "pyrocko_pyrocko_get_info",
]

if _PYROCKO_PYROCKO_AVAILABLE:
    _logger.info("pyrocko/pyrocko adapter configured")
else:
    _logger.debug("pyrocko/pyrocko adapter not configured")
