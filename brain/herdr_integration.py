"""herdr integration for OKTIMAS.

herdr (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/herdrdev/herdr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HERDR_URL',)
_HERDR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HERDR_ENDPOINT = _val
        break
_HERDR_AVAILABLE = bool(_HERDR_ENDPOINT)
_HERDR_IMPORT_ERROR = None if _HERDR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the herdr adapter"
)


_logger = logging.getLogger("oktimas.herdr")


def is_herdr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HERDR_AVAILABLE


def herdr_memory_add(text: str, namespace: str = "herdr") -> str:
    """Store a note in the OKTIMAS memory layer under the herdr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def herdr_memory_search(query: str, namespace: str = "herdr", k: int = 3) -> list:
    """Search OKTIMAS memory for herdr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def herdr_get_info() -> dict:
    """Return herdr integration info for discovery/registry."""
    return {
        "name": "herdr",
        "repo": "https://github.com/herdrdev/herdr",
        "license": "unverified",
        "kind": "adapter",
        "available": _HERDR_AVAILABLE,
        "load_error": _HERDR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_herdr_available",
            "herdr_memory_add",
            "herdr_memory_search",
        ],
    }


__all__ = [
    "is_herdr_available",
    "herdr_memory_add",
    "herdr_memory_search",
    "herdr_get_info",
]

if _HERDR_AVAILABLE:
    _logger.info("herdr adapter configured")
else:
    _logger.debug("herdr adapter not configured")
