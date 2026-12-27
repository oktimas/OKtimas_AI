"""Tetragon integration for OKTIMAS.

Tetragon (unverified) [279] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cilium/tetragon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TETRAGON_URL',)
_TETRAGON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TETRAGON_ENDPOINT = _val
        break
_TETRAGON_AVAILABLE = bool(_TETRAGON_ENDPOINT)
_TETRAGON_IMPORT_ERROR = None if _TETRAGON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tetragon adapter"
)


_logger = logging.getLogger("oktimas.tetragon")


def is_tetragon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TETRAGON_AVAILABLE


def tetragon_memory_add(text: str, namespace: str = "tetragon") -> str:
    """Store a note in the OKTIMAS memory layer under the Tetragon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tetragon_memory_search(query: str, namespace: str = "tetragon", k: int = 3) -> list:
    """Search OKTIMAS memory for Tetragon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tetragon_get_info() -> dict:
    """Return Tetragon integration info for discovery/registry."""
    return {
        "name": "Tetragon",
        "repo": "https://github.com/cilium/tetragon",
        "license": "unverified",
        "kind": "adapter",
        "available": _TETRAGON_AVAILABLE,
        "load_error": _TETRAGON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tetragon_available",
            "tetragon_memory_add",
            "tetragon_memory_search",
        ],
    }


__all__ = [
    "is_tetragon_available",
    "tetragon_memory_add",
    "tetragon_memory_search",
    "tetragon_get_info",
]

if _TETRAGON_AVAILABLE:
    _logger.info("Tetragon adapter configured")
else:
    _logger.debug("Tetragon adapter not configured")
