"""ncclient/ncclient integration for OKTIMAS.

ncclient/ncclient (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ncclient/ncclient

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NCCLIENT_NCCLIENT_URL',)
_NCCLIENT_NCCLIENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NCCLIENT_NCCLIENT_ENDPOINT = _val
        break
_NCCLIENT_NCCLIENT_AVAILABLE = bool(_NCCLIENT_NCCLIENT_ENDPOINT)
_NCCLIENT_NCCLIENT_IMPORT_ERROR = None if _NCCLIENT_NCCLIENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ncclient/ncclient adapter"
)


_logger = logging.getLogger("oktimas.ncclient_ncclient")


def is_ncclient_ncclient_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NCCLIENT_NCCLIENT_AVAILABLE


def ncclient_ncclient_memory_add(text: str, namespace: str = "ncclient_ncclient") -> str:
    """Store a note in the OKTIMAS memory layer under the ncclient/ncclient namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ncclient_ncclient_memory_search(query: str, namespace: str = "ncclient_ncclient", k: int = 3) -> list:
    """Search OKTIMAS memory for ncclient/ncclient notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ncclient_ncclient_get_info() -> dict:
    """Return ncclient/ncclient integration info for discovery/registry."""
    return {
        "name": "ncclient/ncclient",
        "repo": "https://github.com/ncclient/ncclient",
        "license": "unverified",
        "kind": "adapter",
        "available": _NCCLIENT_NCCLIENT_AVAILABLE,
        "load_error": _NCCLIENT_NCCLIENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ncclient_ncclient_available",
            "ncclient_ncclient_memory_add",
            "ncclient_ncclient_memory_search",
        ],
    }


__all__ = [
    "is_ncclient_ncclient_available",
    "ncclient_ncclient_memory_add",
    "ncclient_ncclient_memory_search",
    "ncclient_ncclient_get_info",
]

if _NCCLIENT_NCCLIENT_AVAILABLE:
    _logger.info("ncclient/ncclient adapter configured")
else:
    _logger.debug("ncclient/ncclient adapter not configured")
