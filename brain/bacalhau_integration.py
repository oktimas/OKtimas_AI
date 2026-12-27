"""Bacalhau integration for OKTIMAS.

Bacalhau (unverified) [414] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bacalhau-project/bacalhau

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BACALHAU_URL',)
_BACALHAU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BACALHAU_ENDPOINT = _val
        break
_BACALHAU_AVAILABLE = bool(_BACALHAU_ENDPOINT)
_BACALHAU_IMPORT_ERROR = None if _BACALHAU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bacalhau adapter"
)


_logger = logging.getLogger("oktimas.bacalhau")


def is_bacalhau_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BACALHAU_AVAILABLE


def bacalhau_memory_add(text: str, namespace: str = "bacalhau") -> str:
    """Store a note in the OKTIMAS memory layer under the Bacalhau namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bacalhau_memory_search(query: str, namespace: str = "bacalhau", k: int = 3) -> list:
    """Search OKTIMAS memory for Bacalhau notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bacalhau_get_info() -> dict:
    """Return Bacalhau integration info for discovery/registry."""
    return {
        "name": "Bacalhau",
        "repo": "https://github.com/bacalhau-project/bacalhau",
        "license": "unverified",
        "kind": "adapter",
        "available": _BACALHAU_AVAILABLE,
        "load_error": _BACALHAU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bacalhau_available",
            "bacalhau_memory_add",
            "bacalhau_memory_search",
        ],
    }


__all__ = [
    "is_bacalhau_available",
    "bacalhau_memory_add",
    "bacalhau_memory_search",
    "bacalhau_get_info",
]

if _BACALHAU_AVAILABLE:
    _logger.info("Bacalhau adapter configured")
else:
    _logger.debug("Bacalhau adapter not configured")
