"""Comfy-Org/ComfyUI-Manager integration for OKTIMAS.

Comfy-Org/ComfyUI-Manager (GPL-3.0) [1646] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Comfy-Org/ComfyUI-Manager

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMFYUI_MANAGER_URL',)
_COMFYUI_MANAGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMFYUI_MANAGER_ENDPOINT = _val
        break
_COMFYUI_MANAGER_AVAILABLE = bool(_COMFYUI_MANAGER_ENDPOINT)
_COMFYUI_MANAGER_IMPORT_ERROR = None if _COMFYUI_MANAGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Comfy-Org/ComfyUI-Manager adapter"
)


_logger = logging.getLogger("oktimas.comfyui_manager")


def is_comfyui_manager_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMFYUI_MANAGER_AVAILABLE


def comfyui_manager_memory_add(text: str, namespace: str = "comfyui_manager") -> str:
    """Store a note in the OKTIMAS memory layer under the Comfy-Org/ComfyUI-Manager namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def comfyui_manager_memory_search(query: str, namespace: str = "comfyui_manager", k: int = 3) -> list:
    """Search OKTIMAS memory for Comfy-Org/ComfyUI-Manager notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def comfyui_manager_get_info() -> dict:
    """Return Comfy-Org/ComfyUI-Manager integration info for discovery/registry."""
    return {
        "name": "Comfy-Org/ComfyUI-Manager",
        "repo": "https://github.com/Comfy-Org/ComfyUI-Manager",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _COMFYUI_MANAGER_AVAILABLE,
        "load_error": _COMFYUI_MANAGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_comfyui_manager_available",
            "comfyui_manager_memory_add",
            "comfyui_manager_memory_search",
        ],
    }


__all__ = [
    "is_comfyui_manager_available",
    "comfyui_manager_memory_add",
    "comfyui_manager_memory_search",
    "comfyui_manager_get_info",
]

if _COMFYUI_MANAGER_AVAILABLE:
    _logger.info("Comfy-Org/ComfyUI-Manager adapter configured")
else:
    _logger.debug("Comfy-Org/ComfyUI-Manager adapter not configured")
