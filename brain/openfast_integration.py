"""OpenFAST integration for OKTIMAS.

OpenFAST (unverified) [824] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenFAST/openfast

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENFAST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENFAST_ENDPOINT = _val
        break
_OPENFAST_AVAILABLE = bool(_OPENFAST_ENDPOINT)
_OPENFAST_IMPORT_ERROR = None if _OPENFAST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenFAST adapter"
)


_logger = logging.getLogger("oktimas.openfast")


def is_openfast_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENFAST_AVAILABLE


def openfast_memory_add(text: str, namespace: str = "openfast") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenFAST namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openfast_memory_search(query: str, namespace: str = "openfast", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenFAST notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openfast_get_info() -> dict:
    """Return OpenFAST integration info for discovery/registry."""
    return {
        "name": "OpenFAST",
        "repo": "https://github.com/OpenFAST/openfast",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENFAST_AVAILABLE,
        "load_error": _OPENFAST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openfast_available",
            "openfast_memory_add",
            "openfast_memory_search",
        ],
    }


__all__ = [
    "is_openfast_available",
    "openfast_memory_add",
    "openfast_memory_search",
    "openfast_get_info",
]

if _OPENFAST_AVAILABLE:
    _logger.info("OpenFAST adapter configured")
else:
    _logger.debug("OpenFAST adapter not configured")
