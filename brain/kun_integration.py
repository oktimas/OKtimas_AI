"""Kun integration for OKTIMAS.

Kun (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kunagent/kun

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUN_URL',)
_KUN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUN_ENDPOINT = _val
        break
_KUN_AVAILABLE = bool(_KUN_ENDPOINT)
_KUN_IMPORT_ERROR = None if _KUN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kun adapter"
)


_logger = logging.getLogger("oktimas.kun")


def is_kun_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUN_AVAILABLE


def kun_memory_add(text: str, namespace: str = "kun") -> str:
    """Store a note in the OKTIMAS memory layer under the Kun namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kun_memory_search(query: str, namespace: str = "kun", k: int = 3) -> list:
    """Search OKTIMAS memory for Kun notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kun_get_info() -> dict:
    """Return Kun integration info for discovery/registry."""
    return {
        "name": "Kun",
        "repo": "https://github.com/kunagent/kun",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUN_AVAILABLE,
        "load_error": _KUN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kun_available",
            "kun_memory_add",
            "kun_memory_search",
        ],
    }


__all__ = [
    "is_kun_available",
    "kun_memory_add",
    "kun_memory_search",
    "kun_get_info",
]

if _KUN_AVAILABLE:
    _logger.info("Kun adapter configured")
else:
    _logger.debug("Kun adapter not configured")
