"""noVNC integration for OKTIMAS.

noVNC (unverified) [57] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/novnc/noVNC

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOVNC_URL',)
_NOVNC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOVNC_ENDPOINT = _val
        break
_NOVNC_AVAILABLE = bool(_NOVNC_ENDPOINT)
_NOVNC_IMPORT_ERROR = None if _NOVNC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the noVNC adapter"
)


_logger = logging.getLogger("oktimas.novnc")


def is_novnc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOVNC_AVAILABLE


def novnc_memory_add(text: str, namespace: str = "novnc") -> str:
    """Store a note in the OKTIMAS memory layer under the noVNC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def novnc_memory_search(query: str, namespace: str = "novnc", k: int = 3) -> list:
    """Search OKTIMAS memory for noVNC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def novnc_get_info() -> dict:
    """Return noVNC integration info for discovery/registry."""
    return {
        "name": "noVNC",
        "repo": "https://github.com/novnc/noVNC",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOVNC_AVAILABLE,
        "load_error": _NOVNC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_novnc_available",
            "novnc_memory_add",
            "novnc_memory_search",
        ],
    }


__all__ = [
    "is_novnc_available",
    "novnc_memory_add",
    "novnc_memory_search",
    "novnc_get_info",
]

if _NOVNC_AVAILABLE:
    _logger.info("noVNC adapter configured")
else:
    _logger.debug("noVNC adapter not configured")
