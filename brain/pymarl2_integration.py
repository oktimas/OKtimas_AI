"""PyMARL2 integration for OKTIMAS.

PyMARL2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hijkzzz/pymarl2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYMARL2_URL',)
_PYMARL2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYMARL2_ENDPOINT = _val
        break
_PYMARL2_AVAILABLE = bool(_PYMARL2_ENDPOINT)
_PYMARL2_IMPORT_ERROR = None if _PYMARL2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PyMARL2 adapter"
)


_logger = logging.getLogger("oktimas.pymarl2")


def is_pymarl2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYMARL2_AVAILABLE


def pymarl2_memory_add(text: str, namespace: str = "pymarl2") -> str:
    """Store a note in the OKTIMAS memory layer under the PyMARL2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pymarl2_memory_search(query: str, namespace: str = "pymarl2", k: int = 3) -> list:
    """Search OKTIMAS memory for PyMARL2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pymarl2_get_info() -> dict:
    """Return PyMARL2 integration info for discovery/registry."""
    return {
        "name": "PyMARL2",
        "repo": "https://github.com/hijkzzz/pymarl2",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYMARL2_AVAILABLE,
        "load_error": _PYMARL2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pymarl2_available",
            "pymarl2_memory_add",
            "pymarl2_memory_search",
        ],
    }


__all__ = [
    "is_pymarl2_available",
    "pymarl2_memory_add",
    "pymarl2_memory_search",
    "pymarl2_get_info",
]

if _PYMARL2_AVAILABLE:
    _logger.info("PyMARL2 adapter configured")
else:
    _logger.debug("PyMARL2 adapter not configured")
