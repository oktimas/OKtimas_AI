"""k2 integration for OKTIMAS.

k2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/k2-fsa/k2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('K2_URL',)
_K2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _K2_ENDPOINT = _val
        break
_K2_AVAILABLE = bool(_K2_ENDPOINT)
_K2_IMPORT_ERROR = None if _K2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the k2 adapter"
)


_logger = logging.getLogger("oktimas.k2")


def is_k2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _K2_AVAILABLE


def k2_memory_add(text: str, namespace: str = "k2") -> str:
    """Store a note in the OKTIMAS memory layer under the k2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def k2_memory_search(query: str, namespace: str = "k2", k: int = 3) -> list:
    """Search OKTIMAS memory for k2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def k2_get_info() -> dict:
    """Return k2 integration info for discovery/registry."""
    return {
        "name": "k2",
        "repo": "https://github.com/k2-fsa/k2",
        "license": "unverified",
        "kind": "adapter",
        "available": _K2_AVAILABLE,
        "load_error": _K2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_k2_available",
            "k2_memory_add",
            "k2_memory_search",
        ],
    }


__all__ = [
    "is_k2_available",
    "k2_memory_add",
    "k2_memory_search",
    "k2_get_info",
]

if _K2_AVAILABLE:
    _logger.info("k2 adapter configured")
else:
    _logger.debug("k2 adapter not configured")
