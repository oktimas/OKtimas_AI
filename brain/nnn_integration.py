"""nnn integration for OKTIMAS.

nnn (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jarun/nnn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NNN_URL',)
_NNN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NNN_ENDPOINT = _val
        break
_NNN_AVAILABLE = bool(_NNN_ENDPOINT)
_NNN_IMPORT_ERROR = None if _NNN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nnn adapter"
)


_logger = logging.getLogger("oktimas.nnn")


def is_nnn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NNN_AVAILABLE


def nnn_memory_add(text: str, namespace: str = "nnn") -> str:
    """Store a note in the OKTIMAS memory layer under the nnn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nnn_memory_search(query: str, namespace: str = "nnn", k: int = 3) -> list:
    """Search OKTIMAS memory for nnn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nnn_get_info() -> dict:
    """Return nnn integration info for discovery/registry."""
    return {
        "name": "nnn",
        "repo": "https://github.com/jarun/nnn",
        "license": "unverified",
        "kind": "adapter",
        "available": _NNN_AVAILABLE,
        "load_error": _NNN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nnn_available",
            "nnn_memory_add",
            "nnn_memory_search",
        ],
    }


__all__ = [
    "is_nnn_available",
    "nnn_memory_add",
    "nnn_memory_search",
    "nnn_get_info",
]

if _NNN_AVAILABLE:
    _logger.info("nnn adapter configured")
else:
    _logger.debug("nnn adapter not configured")
