"""Aim integration for OKTIMAS.

Aim (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aimhubio/aim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIMHUBIO_AIM_URL',)
_AIMHUBIO_AIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIMHUBIO_AIM_ENDPOINT = _val
        break
_AIMHUBIO_AIM_AVAILABLE = bool(_AIMHUBIO_AIM_ENDPOINT)
_AIMHUBIO_AIM_IMPORT_ERROR = None if _AIMHUBIO_AIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Aim adapter"
)


_logger = logging.getLogger("oktimas.aimhubio_aim")


def is_aimhubio_aim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIMHUBIO_AIM_AVAILABLE


def aimhubio_aim_memory_add(text: str, namespace: str = "aimhubio_aim") -> str:
    """Store a note in the OKTIMAS memory layer under the Aim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aimhubio_aim_memory_search(query: str, namespace: str = "aimhubio_aim", k: int = 3) -> list:
    """Search OKTIMAS memory for Aim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aimhubio_aim_get_info() -> dict:
    """Return Aim integration info for discovery/registry."""
    return {
        "name": "Aim",
        "repo": "https://github.com/aimhubio/aim",
        "license": "unverified",
        "kind": "adapter",
        "available": _AIMHUBIO_AIM_AVAILABLE,
        "load_error": _AIMHUBIO_AIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aimhubio_aim_available",
            "aimhubio_aim_memory_add",
            "aimhubio_aim_memory_search",
        ],
    }


__all__ = [
    "is_aimhubio_aim_available",
    "aimhubio_aim_memory_add",
    "aimhubio_aim_memory_search",
    "aimhubio_aim_get_info",
]

if _AIMHUBIO_AIM_AVAILABLE:
    _logger.info("Aim adapter configured")
else:
    _logger.debug("Aim adapter not configured")
