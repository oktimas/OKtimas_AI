"""duolicious/frontend integration for OKTIMAS.

duolicious/frontend (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/duolicious/frontend

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DUOLICIOUS_FRONTEND_URL',)
_DUOLICIOUS_FRONTEND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DUOLICIOUS_FRONTEND_ENDPOINT = _val
        break
_DUOLICIOUS_FRONTEND_AVAILABLE = bool(_DUOLICIOUS_FRONTEND_ENDPOINT)
_DUOLICIOUS_FRONTEND_IMPORT_ERROR = None if _DUOLICIOUS_FRONTEND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the duolicious/frontend adapter"
)


_logger = logging.getLogger("oktimas.duolicious_frontend")


def is_duolicious_frontend_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DUOLICIOUS_FRONTEND_AVAILABLE


def duolicious_frontend_memory_add(text: str, namespace: str = "duolicious_frontend") -> str:
    """Store a note in the OKTIMAS memory layer under the duolicious/frontend namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def duolicious_frontend_memory_search(query: str, namespace: str = "duolicious_frontend", k: int = 3) -> list:
    """Search OKTIMAS memory for duolicious/frontend notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def duolicious_frontend_get_info() -> dict:
    """Return duolicious/frontend integration info for discovery/registry."""
    return {
        "name": "duolicious/frontend",
        "repo": "https://github.com/duolicious/frontend",
        "license": "unverified",
        "kind": "adapter",
        "available": _DUOLICIOUS_FRONTEND_AVAILABLE,
        "load_error": _DUOLICIOUS_FRONTEND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_duolicious_frontend_available",
            "duolicious_frontend_memory_add",
            "duolicious_frontend_memory_search",
        ],
    }


__all__ = [
    "is_duolicious_frontend_available",
    "duolicious_frontend_memory_add",
    "duolicious_frontend_memory_search",
    "duolicious_frontend_get_info",
]

if _DUOLICIOUS_FRONTEND_AVAILABLE:
    _logger.info("duolicious/frontend adapter configured")
else:
    _logger.debug("duolicious/frontend adapter not configured")
