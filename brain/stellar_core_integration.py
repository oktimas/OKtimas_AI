"""Stellar Core integration for OKTIMAS.

Stellar Core (unverified) [498] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stellar/stellar-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STELLAR_CORE_URL',)
_STELLAR_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STELLAR_CORE_ENDPOINT = _val
        break
_STELLAR_CORE_AVAILABLE = bool(_STELLAR_CORE_ENDPOINT)
_STELLAR_CORE_IMPORT_ERROR = None if _STELLAR_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Stellar Core adapter"
)


_logger = logging.getLogger("oktimas.stellar_core")


def is_stellar_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STELLAR_CORE_AVAILABLE


def stellar_core_memory_add(text: str, namespace: str = "stellar_core") -> str:
    """Store a note in the OKTIMAS memory layer under the Stellar Core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stellar_core_memory_search(query: str, namespace: str = "stellar_core", k: int = 3) -> list:
    """Search OKTIMAS memory for Stellar Core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stellar_core_get_info() -> dict:
    """Return Stellar Core integration info for discovery/registry."""
    return {
        "name": "Stellar Core",
        "repo": "https://github.com/stellar/stellar-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _STELLAR_CORE_AVAILABLE,
        "load_error": _STELLAR_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stellar_core_available",
            "stellar_core_memory_add",
            "stellar_core_memory_search",
        ],
    }


__all__ = [
    "is_stellar_core_available",
    "stellar_core_memory_add",
    "stellar_core_memory_search",
    "stellar_core_get_info",
]

if _STELLAR_CORE_AVAILABLE:
    _logger.info("Stellar Core adapter configured")
else:
    _logger.debug("Stellar Core adapter not configured")
