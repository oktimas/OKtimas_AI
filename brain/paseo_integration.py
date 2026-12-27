"""paseo integration for OKTIMAS.

paseo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getpaseo/paseo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PASEO_URL',)
_PASEO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PASEO_ENDPOINT = _val
        break
_PASEO_AVAILABLE = bool(_PASEO_ENDPOINT)
_PASEO_IMPORT_ERROR = None if _PASEO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the paseo adapter"
)


_logger = logging.getLogger("oktimas.paseo")


def is_paseo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PASEO_AVAILABLE


def paseo_memory_add(text: str, namespace: str = "paseo") -> str:
    """Store a note in the OKTIMAS memory layer under the paseo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paseo_memory_search(query: str, namespace: str = "paseo", k: int = 3) -> list:
    """Search OKTIMAS memory for paseo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paseo_get_info() -> dict:
    """Return paseo integration info for discovery/registry."""
    return {
        "name": "paseo",
        "repo": "https://github.com/getpaseo/paseo",
        "license": "unverified",
        "kind": "adapter",
        "available": _PASEO_AVAILABLE,
        "load_error": _PASEO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paseo_available",
            "paseo_memory_add",
            "paseo_memory_search",
        ],
    }


__all__ = [
    "is_paseo_available",
    "paseo_memory_add",
    "paseo_memory_search",
    "paseo_get_info",
]

if _PASEO_AVAILABLE:
    _logger.info("paseo adapter configured")
else:
    _logger.debug("paseo adapter not configured")
