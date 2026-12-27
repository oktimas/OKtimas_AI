"""Nevermined integration for OKTIMAS.

Nevermined (unverified) [487] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nevermined-io/payments

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEVERMINED_URL',)
_NEVERMINED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEVERMINED_ENDPOINT = _val
        break
_NEVERMINED_AVAILABLE = bool(_NEVERMINED_ENDPOINT)
_NEVERMINED_IMPORT_ERROR = None if _NEVERMINED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nevermined adapter"
)


_logger = logging.getLogger("oktimas.nevermined")


def is_nevermined_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEVERMINED_AVAILABLE


def nevermined_memory_add(text: str, namespace: str = "nevermined") -> str:
    """Store a note in the OKTIMAS memory layer under the Nevermined namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nevermined_memory_search(query: str, namespace: str = "nevermined", k: int = 3) -> list:
    """Search OKTIMAS memory for Nevermined notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nevermined_get_info() -> dict:
    """Return Nevermined integration info for discovery/registry."""
    return {
        "name": "Nevermined",
        "repo": "https://github.com/nevermined-io/payments",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEVERMINED_AVAILABLE,
        "load_error": _NEVERMINED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nevermined_available",
            "nevermined_memory_add",
            "nevermined_memory_search",
        ],
    }


__all__ = [
    "is_nevermined_available",
    "nevermined_memory_add",
    "nevermined_memory_search",
    "nevermined_get_info",
]

if _NEVERMINED_AVAILABLE:
    _logger.info("Nevermined adapter configured")
else:
    _logger.debug("Nevermined adapter not configured")
