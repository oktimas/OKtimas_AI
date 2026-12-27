"""TypeScript integration for OKTIMAS.

TypeScript (unverified) [486] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/TypeScript

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TYPESCRIPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TYPESCRIPT_ENDPOINT = _val
        break
_TYPESCRIPT_AVAILABLE = bool(_TYPESCRIPT_ENDPOINT)
_TYPESCRIPT_IMPORT_ERROR = None if _TYPESCRIPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TypeScript adapter"
)


_logger = logging.getLogger("oktimas.typescript")


def is_typescript_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TYPESCRIPT_AVAILABLE


def typescript_memory_add(text: str, namespace: str = "typescript") -> str:
    """Store a note in the OKTIMAS memory layer under the TypeScript namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def typescript_memory_search(query: str, namespace: str = "typescript", k: int = 3) -> list:
    """Search OKTIMAS memory for TypeScript notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def typescript_get_info() -> dict:
    """Return TypeScript integration info for discovery/registry."""
    return {
        "name": "TypeScript",
        "repo": "https://github.com/microsoft/TypeScript",
        "license": "unverified",
        "kind": "adapter",
        "available": _TYPESCRIPT_AVAILABLE,
        "load_error": _TYPESCRIPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_typescript_available",
            "typescript_memory_add",
            "typescript_memory_search",
        ],
    }


__all__ = [
    "is_typescript_available",
    "typescript_memory_add",
    "typescript_memory_search",
    "typescript_get_info",
]

if _TYPESCRIPT_AVAILABLE:
    _logger.info("TypeScript adapter configured")
else:
    _logger.debug("TypeScript adapter not configured")
