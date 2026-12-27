"""casdoor integration for OKTIMAS.

casdoor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/casdoor/casdoor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CASDOOR_URL',)
_CASDOOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CASDOOR_ENDPOINT = _val
        break
_CASDOOR_AVAILABLE = bool(_CASDOOR_ENDPOINT)
_CASDOOR_IMPORT_ERROR = None if _CASDOOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the casdoor adapter"
)


_logger = logging.getLogger("oktimas.casdoor")


def is_casdoor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CASDOOR_AVAILABLE


def casdoor_memory_add(text: str, namespace: str = "casdoor") -> str:
    """Store a note in the OKTIMAS memory layer under the casdoor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def casdoor_memory_search(query: str, namespace: str = "casdoor", k: int = 3) -> list:
    """Search OKTIMAS memory for casdoor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def casdoor_get_info() -> dict:
    """Return casdoor integration info for discovery/registry."""
    return {
        "name": "casdoor",
        "repo": "https://github.com/casdoor/casdoor",
        "license": "unverified",
        "kind": "adapter",
        "available": _CASDOOR_AVAILABLE,
        "load_error": _CASDOOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_casdoor_available",
            "casdoor_memory_add",
            "casdoor_memory_search",
        ],
    }


__all__ = [
    "is_casdoor_available",
    "casdoor_memory_add",
    "casdoor_memory_search",
    "casdoor_get_info",
]

if _CASDOOR_AVAILABLE:
    _logger.info("casdoor adapter configured")
else:
    _logger.debug("casdoor adapter not configured")
