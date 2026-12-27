"""genthalili/searoute-py integration for OKTIMAS.

genthalili/searoute-py (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/genthalili/searoute-py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENTHALILI_SEAROUTE_PY_URL',)
_GENTHALILI_SEAROUTE_PY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENTHALILI_SEAROUTE_PY_ENDPOINT = _val
        break
_GENTHALILI_SEAROUTE_PY_AVAILABLE = bool(_GENTHALILI_SEAROUTE_PY_ENDPOINT)
_GENTHALILI_SEAROUTE_PY_IMPORT_ERROR = None if _GENTHALILI_SEAROUTE_PY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the genthalili/searoute-py adapter"
)


_logger = logging.getLogger("oktimas.genthalili_searoute_py")


def is_genthalili_searoute_py_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENTHALILI_SEAROUTE_PY_AVAILABLE


def genthalili_searoute_py_memory_add(text: str, namespace: str = "genthalili_searoute_py") -> str:
    """Store a note in the OKTIMAS memory layer under the genthalili/searoute-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genthalili_searoute_py_memory_search(query: str, namespace: str = "genthalili_searoute_py", k: int = 3) -> list:
    """Search OKTIMAS memory for genthalili/searoute-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genthalili_searoute_py_get_info() -> dict:
    """Return genthalili/searoute-py integration info for discovery/registry."""
    return {
        "name": "genthalili/searoute-py",
        "repo": "https://github.com/genthalili/searoute-py",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENTHALILI_SEAROUTE_PY_AVAILABLE,
        "load_error": _GENTHALILI_SEAROUTE_PY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genthalili_searoute_py_available",
            "genthalili_searoute_py_memory_add",
            "genthalili_searoute_py_memory_search",
        ],
    }


__all__ = [
    "is_genthalili_searoute_py_available",
    "genthalili_searoute_py_memory_add",
    "genthalili_searoute_py_memory_search",
    "genthalili_searoute_py_get_info",
]

if _GENTHALILI_SEAROUTE_PY_AVAILABLE:
    _logger.info("genthalili/searoute-py adapter configured")
else:
    _logger.debug("genthalili/searoute-py adapter not configured")
