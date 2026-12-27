"""trilinos/Trilinos integration for OKTIMAS.

trilinos/Trilinos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trilinos/Trilinos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRILINOS_TRILINOS_URL',)
_TRILINOS_TRILINOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRILINOS_TRILINOS_ENDPOINT = _val
        break
_TRILINOS_TRILINOS_AVAILABLE = bool(_TRILINOS_TRILINOS_ENDPOINT)
_TRILINOS_TRILINOS_IMPORT_ERROR = None if _TRILINOS_TRILINOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the trilinos/Trilinos adapter"
)


_logger = logging.getLogger("oktimas.trilinos_trilinos")


def is_trilinos_trilinos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRILINOS_TRILINOS_AVAILABLE


def trilinos_trilinos_memory_add(text: str, namespace: str = "trilinos_trilinos") -> str:
    """Store a note in the OKTIMAS memory layer under the trilinos/Trilinos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trilinos_trilinos_memory_search(query: str, namespace: str = "trilinos_trilinos", k: int = 3) -> list:
    """Search OKTIMAS memory for trilinos/Trilinos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trilinos_trilinos_get_info() -> dict:
    """Return trilinos/Trilinos integration info for discovery/registry."""
    return {
        "name": "trilinos/Trilinos",
        "repo": "https://github.com/trilinos/Trilinos",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRILINOS_TRILINOS_AVAILABLE,
        "load_error": _TRILINOS_TRILINOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trilinos_trilinos_available",
            "trilinos_trilinos_memory_add",
            "trilinos_trilinos_memory_search",
        ],
    }


__all__ = [
    "is_trilinos_trilinos_available",
    "trilinos_trilinos_memory_add",
    "trilinos_trilinos_memory_search",
    "trilinos_trilinos_get_info",
]

if _TRILINOS_TRILINOS_AVAILABLE:
    _logger.info("trilinos/Trilinos adapter configured")
else:
    _logger.debug("trilinos/Trilinos adapter not configured")
