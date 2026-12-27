"""atomacos integration for OKTIMAS.

atomacos (unverified) [72] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pyatom/pyatom

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ATOMACOS_URL',)
_ATOMACOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATOMACOS_ENDPOINT = _val
        break
_ATOMACOS_AVAILABLE = bool(_ATOMACOS_ENDPOINT)
_ATOMACOS_IMPORT_ERROR = None if _ATOMACOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the atomacos adapter"
)


_logger = logging.getLogger("oktimas.atomacos")


def is_atomacos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATOMACOS_AVAILABLE


def atomacos_memory_add(text: str, namespace: str = "atomacos") -> str:
    """Store a note in the OKTIMAS memory layer under the atomacos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def atomacos_memory_search(query: str, namespace: str = "atomacos", k: int = 3) -> list:
    """Search OKTIMAS memory for atomacos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def atomacos_get_info() -> dict:
    """Return atomacos integration info for discovery/registry."""
    return {
        "name": "atomacos",
        "repo": "https://github.com/pyatom/pyatom",
        "license": "unverified",
        "kind": "adapter",
        "available": _ATOMACOS_AVAILABLE,
        "load_error": _ATOMACOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_atomacos_available",
            "atomacos_memory_add",
            "atomacos_memory_search",
        ],
    }


__all__ = [
    "is_atomacos_available",
    "atomacos_memory_add",
    "atomacos_memory_search",
    "atomacos_get_info",
]

if _ATOMACOS_AVAILABLE:
    _logger.info("atomacos adapter configured")
else:
    _logger.debug("atomacos adapter not configured")
