"""MaiBot integration for OKTIMAS.

MaiBot (license GPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mai-with-u/maibot

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAI_WITH_U_MAIBOT_URL',)
_MAI_WITH_U_MAIBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAI_WITH_U_MAIBOT_ENDPOINT = _val
        break
_MAI_WITH_U_MAIBOT_AVAILABLE = bool(_MAI_WITH_U_MAIBOT_ENDPOINT)
_MAI_WITH_U_MAIBOT_IMPORT_ERROR = None if _MAI_WITH_U_MAIBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MaiBot adapter"
)


_logger = logging.getLogger("oktimas.mai_with_u_maibot")


def is_mai_with_u_maibot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAI_WITH_U_MAIBOT_AVAILABLE


def mai_with_u_maibot_memory_add(text: str, namespace: str = "mai_with_u_maibot") -> str:
    """Store a note in the OKTIMAS memory layer under the MaiBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mai_with_u_maibot_memory_search(query: str, namespace: str = "mai_with_u_maibot", k: int = 3) -> list:
    """Search OKTIMAS memory for MaiBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mai_with_u_maibot_get_info() -> dict:
    """Return MaiBot integration info for discovery/registry."""
    return {
        "name": "MaiBot",
        "repo": "https://github.com/mai-with-u/maibot",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _MAI_WITH_U_MAIBOT_AVAILABLE,
        "load_error": _MAI_WITH_U_MAIBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mai_with_u_maibot_available",
            "mai_with_u_maibot_memory_add",
            "mai_with_u_maibot_memory_search",
        ],
    }


__all__ = [
    "is_mai_with_u_maibot_available",
    "mai_with_u_maibot_memory_add",
    "mai_with_u_maibot_memory_search",
    "mai_with_u_maibot_get_info",
]

if _MAI_WITH_U_MAIBOT_AVAILABLE:
    _logger.info("MaiBot adapter configured")
else:
    _logger.debug("MaiBot adapter not configured")
