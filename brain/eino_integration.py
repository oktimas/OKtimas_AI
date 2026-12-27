"""eino integration for OKTIMAS.

eino (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloudwego/eino

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EINO_URL',)
_EINO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EINO_ENDPOINT = _val
        break
_EINO_AVAILABLE = bool(_EINO_ENDPOINT)
_EINO_IMPORT_ERROR = None if _EINO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eino adapter"
)


_logger = logging.getLogger("oktimas.eino")


def is_eino_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EINO_AVAILABLE


def eino_memory_add(text: str, namespace: str = "eino") -> str:
    """Store a note in the OKTIMAS memory layer under the eino namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eino_memory_search(query: str, namespace: str = "eino", k: int = 3) -> list:
    """Search OKTIMAS memory for eino notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eino_get_info() -> dict:
    """Return eino integration info for discovery/registry."""
    return {
        "name": "eino",
        "repo": "https://github.com/cloudwego/eino",
        "license": "unverified",
        "kind": "adapter",
        "available": _EINO_AVAILABLE,
        "load_error": _EINO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eino_available",
            "eino_memory_add",
            "eino_memory_search",
        ],
    }


__all__ = [
    "is_eino_available",
    "eino_memory_add",
    "eino_memory_search",
    "eino_get_info",
]

if _EINO_AVAILABLE:
    _logger.info("eino adapter configured")
else:
    _logger.debug("eino adapter not configured")
