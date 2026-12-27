"""rommapp/romm integration for OKTIMAS.

rommapp/romm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rommapp/romm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROMMAPP_ROMM_URL',)
_ROMMAPP_ROMM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROMMAPP_ROMM_ENDPOINT = _val
        break
_ROMMAPP_ROMM_AVAILABLE = bool(_ROMMAPP_ROMM_ENDPOINT)
_ROMMAPP_ROMM_IMPORT_ERROR = None if _ROMMAPP_ROMM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rommapp/romm adapter"
)


_logger = logging.getLogger("oktimas.rommapp_romm")


def is_rommapp_romm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROMMAPP_ROMM_AVAILABLE


def rommapp_romm_memory_add(text: str, namespace: str = "rommapp_romm") -> str:
    """Store a note in the OKTIMAS memory layer under the rommapp/romm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rommapp_romm_memory_search(query: str, namespace: str = "rommapp_romm", k: int = 3) -> list:
    """Search OKTIMAS memory for rommapp/romm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rommapp_romm_get_info() -> dict:
    """Return rommapp/romm integration info for discovery/registry."""
    return {
        "name": "rommapp/romm",
        "repo": "https://github.com/rommapp/romm",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROMMAPP_ROMM_AVAILABLE,
        "load_error": _ROMMAPP_ROMM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rommapp_romm_available",
            "rommapp_romm_memory_add",
            "rommapp_romm_memory_search",
        ],
    }


__all__ = [
    "is_rommapp_romm_available",
    "rommapp_romm_memory_add",
    "rommapp_romm_memory_search",
    "rommapp_romm_get_info",
]

if _ROMMAPP_ROMM_AVAILABLE:
    _logger.info("rommapp/romm adapter configured")
else:
    _logger.debug("rommapp/romm adapter not configured")
