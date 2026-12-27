"""NVIDIA Warp integration for OKTIMAS.

NVIDIA Warp (unverified) [358] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/warp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVIDIA_WARP_URL',)
_NVIDIA_WARP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVIDIA_WARP_ENDPOINT = _val
        break
_NVIDIA_WARP_AVAILABLE = bool(_NVIDIA_WARP_ENDPOINT)
_NVIDIA_WARP_IMPORT_ERROR = None if _NVIDIA_WARP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NVIDIA Warp adapter"
)


_logger = logging.getLogger("oktimas.nvidia_warp")


def is_nvidia_warp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVIDIA_WARP_AVAILABLE


def nvidia_warp_memory_add(text: str, namespace: str = "nvidia_warp") -> str:
    """Store a note in the OKTIMAS memory layer under the NVIDIA Warp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvidia_warp_memory_search(query: str, namespace: str = "nvidia_warp", k: int = 3) -> list:
    """Search OKTIMAS memory for NVIDIA Warp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvidia_warp_get_info() -> dict:
    """Return NVIDIA Warp integration info for discovery/registry."""
    return {
        "name": "NVIDIA Warp",
        "repo": "https://github.com/NVIDIA/warp",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVIDIA_WARP_AVAILABLE,
        "load_error": _NVIDIA_WARP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvidia_warp_available",
            "nvidia_warp_memory_add",
            "nvidia_warp_memory_search",
        ],
    }


__all__ = [
    "is_nvidia_warp_available",
    "nvidia_warp_memory_add",
    "nvidia_warp_memory_search",
    "nvidia_warp_get_info",
]

if _NVIDIA_WARP_AVAILABLE:
    _logger.info("NVIDIA Warp adapter configured")
else:
    _logger.debug("NVIDIA Warp adapter not configured")
