"""amplication integration for OKTIMAS.

amplication (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/amplication/amplication

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMPLICATION_URL',)
_AMPLICATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMPLICATION_ENDPOINT = _val
        break
_AMPLICATION_AVAILABLE = bool(_AMPLICATION_ENDPOINT)
_AMPLICATION_IMPORT_ERROR = None if _AMPLICATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the amplication adapter"
)


_logger = logging.getLogger("oktimas.amplication")


def is_amplication_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMPLICATION_AVAILABLE


def amplication_memory_add(text: str, namespace: str = "amplication") -> str:
    """Store a note in the OKTIMAS memory layer under the amplication namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amplication_memory_search(query: str, namespace: str = "amplication", k: int = 3) -> list:
    """Search OKTIMAS memory for amplication notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amplication_get_info() -> dict:
    """Return amplication integration info for discovery/registry."""
    return {
        "name": "amplication",
        "repo": "https://github.com/amplication/amplication",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMPLICATION_AVAILABLE,
        "load_error": _AMPLICATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amplication_available",
            "amplication_memory_add",
            "amplication_memory_search",
        ],
    }


__all__ = [
    "is_amplication_available",
    "amplication_memory_add",
    "amplication_memory_search",
    "amplication_get_info",
]

if _AMPLICATION_AVAILABLE:
    _logger.info("amplication adapter configured")
else:
    _logger.debug("amplication adapter not configured")
