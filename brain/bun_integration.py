"""Bun integration for OKTIMAS.

Bun (unverified) [488] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oven-sh/bun

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BUN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BUN_ENDPOINT = _val
        break
_BUN_AVAILABLE = bool(_BUN_ENDPOINT)
_BUN_IMPORT_ERROR = None if _BUN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bun adapter"
)


_logger = logging.getLogger("oktimas.bun")


def is_bun_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BUN_AVAILABLE


def bun_memory_add(text: str, namespace: str = "bun") -> str:
    """Store a note in the OKTIMAS memory layer under the Bun namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bun_memory_search(query: str, namespace: str = "bun", k: int = 3) -> list:
    """Search OKTIMAS memory for Bun notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bun_get_info() -> dict:
    """Return Bun integration info for discovery/registry."""
    return {
        "name": "Bun",
        "repo": "https://github.com/oven-sh/bun",
        "license": "unverified",
        "kind": "adapter",
        "available": _BUN_AVAILABLE,
        "load_error": _BUN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bun_available",
            "bun_memory_add",
            "bun_memory_search",
        ],
    }


__all__ = [
    "is_bun_available",
    "bun_memory_add",
    "bun_memory_search",
    "bun_get_info",
]

if _BUN_AVAILABLE:
    _logger.info("Bun adapter configured")
else:
    _logger.debug("Bun adapter not configured")
