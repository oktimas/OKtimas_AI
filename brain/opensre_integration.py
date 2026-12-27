"""opensre integration for OKTIMAS.

opensre (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Tracer-Cloud/opensre

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSRE_URL',)
_OPENSRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSRE_ENDPOINT = _val
        break
_OPENSRE_AVAILABLE = bool(_OPENSRE_ENDPOINT)
_OPENSRE_IMPORT_ERROR = None if _OPENSRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opensre adapter"
)


_logger = logging.getLogger("oktimas.opensre")


def is_opensre_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSRE_AVAILABLE


def opensre_memory_add(text: str, namespace: str = "opensre") -> str:
    """Store a note in the OKTIMAS memory layer under the opensre namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensre_memory_search(query: str, namespace: str = "opensre", k: int = 3) -> list:
    """Search OKTIMAS memory for opensre notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensre_get_info() -> dict:
    """Return opensre integration info for discovery/registry."""
    return {
        "name": "opensre",
        "repo": "https://github.com/Tracer-Cloud/opensre",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSRE_AVAILABLE,
        "load_error": _OPENSRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensre_available",
            "opensre_memory_add",
            "opensre_memory_search",
        ],
    }


__all__ = [
    "is_opensre_available",
    "opensre_memory_add",
    "opensre_memory_search",
    "opensre_get_info",
]

if _OPENSRE_AVAILABLE:
    _logger.info("opensre adapter configured")
else:
    _logger.debug("opensre adapter not configured")
