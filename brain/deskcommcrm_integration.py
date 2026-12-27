"""DeskcommCRM integration for OKTIMAS.

DeskcommCRM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/melgarafael/deskcommcrm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DESKCOMMCRM_URL',)
_DESKCOMMCRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DESKCOMMCRM_ENDPOINT = _val
        break
_DESKCOMMCRM_AVAILABLE = bool(_DESKCOMMCRM_ENDPOINT)
_DESKCOMMCRM_IMPORT_ERROR = None if _DESKCOMMCRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeskcommCRM adapter"
)


_logger = logging.getLogger("oktimas.deskcommcrm")


def is_deskcommcrm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DESKCOMMCRM_AVAILABLE


def deskcommcrm_memory_add(text: str, namespace: str = "deskcommcrm") -> str:
    """Store a note in the OKTIMAS memory layer under the DeskcommCRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deskcommcrm_memory_search(query: str, namespace: str = "deskcommcrm", k: int = 3) -> list:
    """Search OKTIMAS memory for DeskcommCRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deskcommcrm_get_info() -> dict:
    """Return DeskcommCRM integration info for discovery/registry."""
    return {
        "name": "DeskcommCRM",
        "repo": "https://github.com/melgarafael/deskcommcrm",
        "license": "unverified",
        "kind": "adapter",
        "available": _DESKCOMMCRM_AVAILABLE,
        "load_error": _DESKCOMMCRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deskcommcrm_available",
            "deskcommcrm_memory_add",
            "deskcommcrm_memory_search",
        ],
    }


__all__ = [
    "is_deskcommcrm_available",
    "deskcommcrm_memory_add",
    "deskcommcrm_memory_search",
    "deskcommcrm_get_info",
]

if _DESKCOMMCRM_AVAILABLE:
    _logger.info("DeskcommCRM adapter configured")
else:
    _logger.debug("DeskcommCRM adapter not configured")
