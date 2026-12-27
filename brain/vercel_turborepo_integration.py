"""turborepo integration for OKTIMAS.

turborepo (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel/turborepo

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VERCEL_TURBOREPO_URL',)
_VERCEL_TURBOREPO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VERCEL_TURBOREPO_ENDPOINT = _val
        break
_VERCEL_TURBOREPO_AVAILABLE = bool(_VERCEL_TURBOREPO_ENDPOINT)
_VERCEL_TURBOREPO_IMPORT_ERROR = None if _VERCEL_TURBOREPO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the turborepo adapter"
)


_logger = logging.getLogger("oktimas.vercel_turborepo")


def is_vercel_turborepo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VERCEL_TURBOREPO_AVAILABLE


def vercel_turborepo_memory_add(text: str, namespace: str = "vercel_turborepo") -> str:
    """Store a note in the OKTIMAS memory layer under the turborepo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vercel_turborepo_memory_search(query: str, namespace: str = "vercel_turborepo", k: int = 3) -> list:
    """Search OKTIMAS memory for turborepo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vercel_turborepo_get_info() -> dict:
    """Return turborepo integration info for discovery/registry."""
    return {
        "name": "turborepo",
        "repo": "https://github.com/vercel/turborepo",
        "license": "MIT",
        "kind": "adapter",
        "available": _VERCEL_TURBOREPO_AVAILABLE,
        "load_error": _VERCEL_TURBOREPO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vercel_turborepo_available",
            "vercel_turborepo_memory_add",
            "vercel_turborepo_memory_search",
        ],
    }


__all__ = [
    "is_vercel_turborepo_available",
    "vercel_turborepo_memory_add",
    "vercel_turborepo_memory_search",
    "vercel_turborepo_get_info",
]

if _VERCEL_TURBOREPO_AVAILABLE:
    _logger.info("turborepo adapter configured")
else:
    _logger.debug("turborepo adapter not configured")
