"""supergateway integration for OKTIMAS.

supergateway (unverified) [590] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/supercorp-ai/supergateway

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPERGATEWAY_URL',)
_SUPERGATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERGATEWAY_ENDPOINT = _val
        break
_SUPERGATEWAY_AVAILABLE = bool(_SUPERGATEWAY_ENDPOINT)
_SUPERGATEWAY_IMPORT_ERROR = None if _SUPERGATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the supergateway adapter"
)


_logger = logging.getLogger("oktimas.supergateway")


def is_supergateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERGATEWAY_AVAILABLE


def supergateway_memory_add(text: str, namespace: str = "supergateway") -> str:
    """Store a note in the OKTIMAS memory layer under the supergateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def supergateway_memory_search(query: str, namespace: str = "supergateway", k: int = 3) -> list:
    """Search OKTIMAS memory for supergateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def supergateway_get_info() -> dict:
    """Return supergateway integration info for discovery/registry."""
    return {
        "name": "supergateway",
        "repo": "https://github.com/supercorp-ai/supergateway",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUPERGATEWAY_AVAILABLE,
        "load_error": _SUPERGATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_supergateway_available",
            "supergateway_memory_add",
            "supergateway_memory_search",
        ],
    }


__all__ = [
    "is_supergateway_available",
    "supergateway_memory_add",
    "supergateway_memory_search",
    "supergateway_get_info",
]

if _SUPERGATEWAY_AVAILABLE:
    _logger.info("supergateway adapter configured")
else:
    _logger.debug("supergateway adapter not configured")
