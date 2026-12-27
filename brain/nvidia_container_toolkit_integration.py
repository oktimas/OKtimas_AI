"""NVIDIA Container Toolkit integration for OKTIMAS.

NVIDIA Container Toolkit (unverified) [391] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/nvidia-container-toolkit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVIDIA_CONTAINER_TOOLKIT_URL',)
_NVIDIA_CONTAINER_TOOLKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVIDIA_CONTAINER_TOOLKIT_ENDPOINT = _val
        break
_NVIDIA_CONTAINER_TOOLKIT_AVAILABLE = bool(_NVIDIA_CONTAINER_TOOLKIT_ENDPOINT)
_NVIDIA_CONTAINER_TOOLKIT_IMPORT_ERROR = None if _NVIDIA_CONTAINER_TOOLKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NVIDIA Container Toolkit adapter"
)


_logger = logging.getLogger("oktimas.nvidia_container_toolkit")


def is_nvidia_container_toolkit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVIDIA_CONTAINER_TOOLKIT_AVAILABLE


def nvidia_container_toolkit_memory_add(text: str, namespace: str = "nvidia_container_toolkit") -> str:
    """Store a note in the OKTIMAS memory layer under the NVIDIA Container Toolkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvidia_container_toolkit_memory_search(query: str, namespace: str = "nvidia_container_toolkit", k: int = 3) -> list:
    """Search OKTIMAS memory for NVIDIA Container Toolkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvidia_container_toolkit_get_info() -> dict:
    """Return NVIDIA Container Toolkit integration info for discovery/registry."""
    return {
        "name": "NVIDIA Container Toolkit",
        "repo": "https://github.com/NVIDIA/nvidia-container-toolkit",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVIDIA_CONTAINER_TOOLKIT_AVAILABLE,
        "load_error": _NVIDIA_CONTAINER_TOOLKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvidia_container_toolkit_available",
            "nvidia_container_toolkit_memory_add",
            "nvidia_container_toolkit_memory_search",
        ],
    }


__all__ = [
    "is_nvidia_container_toolkit_available",
    "nvidia_container_toolkit_memory_add",
    "nvidia_container_toolkit_memory_search",
    "nvidia_container_toolkit_get_info",
]

if _NVIDIA_CONTAINER_TOOLKIT_AVAILABLE:
    _logger.info("NVIDIA Container Toolkit adapter configured")
else:
    _logger.debug("NVIDIA Container Toolkit adapter not configured")
