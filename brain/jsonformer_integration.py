"""Jsonformer integration for OKTIMAS.

Jsonformer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/1rgs/jsonformer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JSONFORMER_URL',)
_JSONFORMER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JSONFORMER_ENDPOINT = _val
        break
_JSONFORMER_AVAILABLE = bool(_JSONFORMER_ENDPOINT)
_JSONFORMER_IMPORT_ERROR = None if _JSONFORMER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jsonformer adapter"
)


_logger = logging.getLogger("oktimas.jsonformer")


def is_jsonformer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JSONFORMER_AVAILABLE


def jsonformer_memory_add(text: str, namespace: str = "jsonformer") -> str:
    """Store a note in the OKTIMAS memory layer under the Jsonformer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jsonformer_memory_search(query: str, namespace: str = "jsonformer", k: int = 3) -> list:
    """Search OKTIMAS memory for Jsonformer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jsonformer_get_info() -> dict:
    """Return Jsonformer integration info for discovery/registry."""
    return {
        "name": "Jsonformer",
        "repo": "https://github.com/1rgs/jsonformer",
        "license": "unverified",
        "kind": "adapter",
        "available": _JSONFORMER_AVAILABLE,
        "load_error": _JSONFORMER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jsonformer_available",
            "jsonformer_memory_add",
            "jsonformer_memory_search",
        ],
    }


__all__ = [
    "is_jsonformer_available",
    "jsonformer_memory_add",
    "jsonformer_memory_search",
    "jsonformer_get_info",
]

if _JSONFORMER_AVAILABLE:
    _logger.info("Jsonformer adapter configured")
else:
    _logger.debug("Jsonformer adapter not configured")
