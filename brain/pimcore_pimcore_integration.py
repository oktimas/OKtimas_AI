"""pimcore/pimcore integration for OKTIMAS.

pimcore/pimcore (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pimcore/pimcore

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PIMCORE_PIMCORE_URL',)
_PIMCORE_PIMCORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PIMCORE_PIMCORE_ENDPOINT = _val
        break
_PIMCORE_PIMCORE_AVAILABLE = bool(_PIMCORE_PIMCORE_ENDPOINT)
_PIMCORE_PIMCORE_IMPORT_ERROR = None if _PIMCORE_PIMCORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pimcore/pimcore adapter"
)


_logger = logging.getLogger("oktimas.pimcore_pimcore")


def is_pimcore_pimcore_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PIMCORE_PIMCORE_AVAILABLE


def pimcore_pimcore_memory_add(text: str, namespace: str = "pimcore_pimcore") -> str:
    """Store a note in the OKTIMAS memory layer under the pimcore/pimcore namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pimcore_pimcore_memory_search(query: str, namespace: str = "pimcore_pimcore", k: int = 3) -> list:
    """Search OKTIMAS memory for pimcore/pimcore notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pimcore_pimcore_get_info() -> dict:
    """Return pimcore/pimcore integration info for discovery/registry."""
    return {
        "name": "pimcore/pimcore",
        "repo": "https://github.com/pimcore/pimcore",
        "license": "unverified",
        "kind": "adapter",
        "available": _PIMCORE_PIMCORE_AVAILABLE,
        "load_error": _PIMCORE_PIMCORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pimcore_pimcore_available",
            "pimcore_pimcore_memory_add",
            "pimcore_pimcore_memory_search",
        ],
    }


__all__ = [
    "is_pimcore_pimcore_available",
    "pimcore_pimcore_memory_add",
    "pimcore_pimcore_memory_search",
    "pimcore_pimcore_get_info",
]

if _PIMCORE_PIMCORE_AVAILABLE:
    _logger.info("pimcore/pimcore adapter configured")
else:
    _logger.debug("pimcore/pimcore adapter not configured")
