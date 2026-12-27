"""Replicate integration for OKTIMAS.

Replicate (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/replicate/replicate-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REPLICATE_URL',)
_REPLICATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REPLICATE_ENDPOINT = _val
        break
_REPLICATE_AVAILABLE = bool(_REPLICATE_ENDPOINT)
_REPLICATE_IMPORT_ERROR = None if _REPLICATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Replicate adapter"
)


_logger = logging.getLogger("oktimas.replicate")


def is_replicate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REPLICATE_AVAILABLE


def replicate_memory_add(text: str, namespace: str = "replicate") -> str:
    """Store a note in the OKTIMAS memory layer under the Replicate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def replicate_memory_search(query: str, namespace: str = "replicate", k: int = 3) -> list:
    """Search OKTIMAS memory for Replicate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def replicate_get_info() -> dict:
    """Return Replicate integration info for discovery/registry."""
    return {
        "name": "Replicate",
        "repo": "https://github.com/replicate/replicate-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _REPLICATE_AVAILABLE,
        "load_error": _REPLICATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_replicate_available",
            "replicate_memory_add",
            "replicate_memory_search",
        ],
    }


__all__ = [
    "is_replicate_available",
    "replicate_memory_add",
    "replicate_memory_search",
    "replicate_get_info",
]

if _REPLICATE_AVAILABLE:
    _logger.info("Replicate adapter configured")
else:
    _logger.debug("Replicate adapter not configured")
