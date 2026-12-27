"""quran.com-frontend-next integration for OKTIMAS.

quran.com-frontend-next (unverified) [1406] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/quran/quran.com-frontend-next

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_QURAN_COM_FRONTEND_NEXT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QURAN_COM_FRONTEND_NEXT_ENDPOINT = _val
        break
_QURAN_COM_FRONTEND_NEXT_AVAILABLE = bool(_QURAN_COM_FRONTEND_NEXT_ENDPOINT)
_QURAN_COM_FRONTEND_NEXT_IMPORT_ERROR = None if _QURAN_COM_FRONTEND_NEXT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the quran.com-frontend-next adapter"
)


_logger = logging.getLogger("oktimas.quran_com_frontend_next")


def is_quran_com_frontend_next_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QURAN_COM_FRONTEND_NEXT_AVAILABLE


def quran_com_frontend_next_memory_add(text: str, namespace: str = "quran_com_frontend_next") -> str:
    """Store a note in the OKTIMAS memory layer under the quran.com-frontend-next namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quran_com_frontend_next_memory_search(query: str, namespace: str = "quran_com_frontend_next", k: int = 3) -> list:
    """Search OKTIMAS memory for quran.com-frontend-next notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quran_com_frontend_next_get_info() -> dict:
    """Return quran.com-frontend-next integration info for discovery/registry."""
    return {
        "name": "quran.com-frontend-next",
        "repo": "https://github.com/quran/quran.com-frontend-next",
        "license": "unverified",
        "kind": "adapter",
        "available": _QURAN_COM_FRONTEND_NEXT_AVAILABLE,
        "load_error": _QURAN_COM_FRONTEND_NEXT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_quran_com_frontend_next_available",
            "quran_com_frontend_next_memory_add",
            "quran_com_frontend_next_memory_search",
        ],
    }


__all__ = [
    "is_quran_com_frontend_next_available",
    "quran_com_frontend_next_memory_add",
    "quran_com_frontend_next_memory_search",
    "quran_com_frontend_next_get_info",
]

if _QURAN_COM_FRONTEND_NEXT_AVAILABLE:
    _logger.info("quran.com-frontend-next adapter configured")
else:
    _logger.debug("quran.com-frontend-next adapter not configured")
