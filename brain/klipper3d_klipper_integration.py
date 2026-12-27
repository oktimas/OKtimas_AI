"""Klipper3d/klipper integration for OKTIMAS.

Klipper3d/klipper (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Klipper3d/klipper

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KLIPPER3D_KLIPPER_URL',)
_KLIPPER3D_KLIPPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KLIPPER3D_KLIPPER_ENDPOINT = _val
        break
_KLIPPER3D_KLIPPER_AVAILABLE = bool(_KLIPPER3D_KLIPPER_ENDPOINT)
_KLIPPER3D_KLIPPER_IMPORT_ERROR = None if _KLIPPER3D_KLIPPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Klipper3d/klipper adapter"
)


_logger = logging.getLogger("oktimas.klipper3d_klipper")


def is_klipper3d_klipper_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KLIPPER3D_KLIPPER_AVAILABLE


def klipper3d_klipper_memory_add(text: str, namespace: str = "klipper3d_klipper") -> str:
    """Store a note in the OKTIMAS memory layer under the Klipper3d/klipper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def klipper3d_klipper_memory_search(query: str, namespace: str = "klipper3d_klipper", k: int = 3) -> list:
    """Search OKTIMAS memory for Klipper3d/klipper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def klipper3d_klipper_get_info() -> dict:
    """Return Klipper3d/klipper integration info for discovery/registry."""
    return {
        "name": "Klipper3d/klipper",
        "repo": "https://github.com/Klipper3d/klipper",
        "license": "unverified",
        "kind": "adapter",
        "available": _KLIPPER3D_KLIPPER_AVAILABLE,
        "load_error": _KLIPPER3D_KLIPPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_klipper3d_klipper_available",
            "klipper3d_klipper_memory_add",
            "klipper3d_klipper_memory_search",
        ],
    }


__all__ = [
    "is_klipper3d_klipper_available",
    "klipper3d_klipper_memory_add",
    "klipper3d_klipper_memory_search",
    "klipper3d_klipper_get_info",
]

if _KLIPPER3D_KLIPPER_AVAILABLE:
    _logger.info("Klipper3d/klipper adapter configured")
else:
    _logger.debug("Klipper3d/klipper adapter not configured")
