"""Deno integration for OKTIMAS.

Deno (unverified) [487] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/denoland/deno

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DENO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DENO_ENDPOINT = _val
        break
_DENO_AVAILABLE = bool(_DENO_ENDPOINT)
_DENO_IMPORT_ERROR = None if _DENO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Deno adapter"
)


_logger = logging.getLogger("oktimas.deno")


def is_deno_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DENO_AVAILABLE


def deno_memory_add(text: str, namespace: str = "deno") -> str:
    """Store a note in the OKTIMAS memory layer under the Deno namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deno_memory_search(query: str, namespace: str = "deno", k: int = 3) -> list:
    """Search OKTIMAS memory for Deno notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deno_get_info() -> dict:
    """Return Deno integration info for discovery/registry."""
    return {
        "name": "Deno",
        "repo": "https://github.com/denoland/deno",
        "license": "unverified",
        "kind": "adapter",
        "available": _DENO_AVAILABLE,
        "load_error": _DENO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deno_available",
            "deno_memory_add",
            "deno_memory_search",
        ],
    }


__all__ = [
    "is_deno_available",
    "deno_memory_add",
    "deno_memory_search",
    "deno_get_info",
]

if _DENO_AVAILABLE:
    _logger.info("Deno adapter configured")
else:
    _logger.debug("Deno adapter not configured")
