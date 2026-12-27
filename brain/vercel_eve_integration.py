"""eve integration for OKTIMAS.

eve (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel/eve

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VERCEL_EVE_URL',)
_VERCEL_EVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VERCEL_EVE_ENDPOINT = _val
        break
_VERCEL_EVE_AVAILABLE = bool(_VERCEL_EVE_ENDPOINT)
_VERCEL_EVE_IMPORT_ERROR = None if _VERCEL_EVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eve adapter"
)


_logger = logging.getLogger("oktimas.vercel_eve")


def is_vercel_eve_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VERCEL_EVE_AVAILABLE


def vercel_eve_memory_add(text: str, namespace: str = "vercel_eve") -> str:
    """Store a note in the OKTIMAS memory layer under the eve namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vercel_eve_memory_search(query: str, namespace: str = "vercel_eve", k: int = 3) -> list:
    """Search OKTIMAS memory for eve notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vercel_eve_get_info() -> dict:
    """Return eve integration info for discovery/registry."""
    return {
        "name": "eve",
        "repo": "https://github.com/vercel/eve",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _VERCEL_EVE_AVAILABLE,
        "load_error": _VERCEL_EVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vercel_eve_available",
            "vercel_eve_memory_add",
            "vercel_eve_memory_search",
        ],
    }


__all__ = [
    "is_vercel_eve_available",
    "vercel_eve_memory_add",
    "vercel_eve_memory_search",
    "vercel_eve_get_info",
]

if _VERCEL_EVE_AVAILABLE:
    _logger.info("eve adapter configured")
else:
    _logger.debug("eve adapter not configured")
