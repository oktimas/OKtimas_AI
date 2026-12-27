"""VoxPoser integration for OKTIMAS.

VoxPoser (unverified) [522] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huangwl18/VoxPoser

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOXPOSER_URL',)
_VOXPOSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOXPOSER_ENDPOINT = _val
        break
_VOXPOSER_AVAILABLE = bool(_VOXPOSER_ENDPOINT)
_VOXPOSER_IMPORT_ERROR = None if _VOXPOSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VoxPoser adapter"
)


_logger = logging.getLogger("oktimas.voxposer")


def is_voxposer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOXPOSER_AVAILABLE


def voxposer_memory_add(text: str, namespace: str = "voxposer") -> str:
    """Store a note in the OKTIMAS memory layer under the VoxPoser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def voxposer_memory_search(query: str, namespace: str = "voxposer", k: int = 3) -> list:
    """Search OKTIMAS memory for VoxPoser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def voxposer_get_info() -> dict:
    """Return VoxPoser integration info for discovery/registry."""
    return {
        "name": "VoxPoser",
        "repo": "https://github.com/huangwl18/VoxPoser",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOXPOSER_AVAILABLE,
        "load_error": _VOXPOSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_voxposer_available",
            "voxposer_memory_add",
            "voxposer_memory_search",
        ],
    }


__all__ = [
    "is_voxposer_available",
    "voxposer_memory_add",
    "voxposer_memory_search",
    "voxposer_get_info",
]

if _VOXPOSER_AVAILABLE:
    _logger.info("VoxPoser adapter configured")
else:
    _logger.debug("VoxPoser adapter not configured")
