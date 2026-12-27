"""VoxCPM integration for OKTIMAS.

VoxCPM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenBMB/VoxCPM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOXCPM_URL',)
_VOXCPM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOXCPM_ENDPOINT = _val
        break
_VOXCPM_AVAILABLE = bool(_VOXCPM_ENDPOINT)
_VOXCPM_IMPORT_ERROR = None if _VOXCPM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VoxCPM adapter"
)


_logger = logging.getLogger("oktimas.voxcpm")


def is_voxcpm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOXCPM_AVAILABLE


def voxcpm_memory_add(text: str, namespace: str = "voxcpm") -> str:
    """Store a note in the OKTIMAS memory layer under the VoxCPM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def voxcpm_memory_search(query: str, namespace: str = "voxcpm", k: int = 3) -> list:
    """Search OKTIMAS memory for VoxCPM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def voxcpm_get_info() -> dict:
    """Return VoxCPM integration info for discovery/registry."""
    return {
        "name": "VoxCPM",
        "repo": "https://github.com/OpenBMB/VoxCPM",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOXCPM_AVAILABLE,
        "load_error": _VOXCPM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_voxcpm_available",
            "voxcpm_memory_add",
            "voxcpm_memory_search",
        ],
    }


__all__ = [
    "is_voxcpm_available",
    "voxcpm_memory_add",
    "voxcpm_memory_search",
    "voxcpm_get_info",
]

if _VOXCPM_AVAILABLE:
    _logger.info("VoxCPM adapter configured")
else:
    _logger.debug("VoxCPM adapter not configured")
