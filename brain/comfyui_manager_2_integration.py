"""ComfyUI-Manager integration for OKTIMAS.

ComfyUI-Manager (GPL-3.0-only) [554] — optional Python package bridge with OKTIMAS memory.
https://github.com/Comfy-Org/ComfyUI-Manager

License: GPL-3.0-only. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_COMFYUI_MANAGER_2_AVAILABLE = False
_COMFYUI_MANAGER_2_IMPORT_ERROR = None
try:
    import comfyui_manager  # type: ignore
    _COMFYUI_MANAGER_2_AVAILABLE = True
    _COMFYUI_MANAGER_2_IMPORT_ERROR = None
except BaseException as exc:
    _COMFYUI_MANAGER_2_AVAILABLE = False
    _COMFYUI_MANAGER_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.comfyui_manager_2")
_ENV_REQUIRED = ('COMFYUI_MANAGER_2_URL',)


def is_comfyui_manager_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _COMFYUI_MANAGER_2_AVAILABLE


def comfyui_manager_2_memory_add(text: str, namespace: str = "comfyui_manager_2") -> str:
    """Store a note in the OKTIMAS memory layer under the ComfyUI-Manager namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def comfyui_manager_2_memory_search(query: str, namespace: str = "comfyui_manager_2", k: int = 3) -> list:
    """Search OKTIMAS memory for ComfyUI-Manager notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def comfyui_manager_2_get_info() -> dict:
    """Return ComfyUI-Manager integration info for discovery/registry."""
    info = {
        "name": "ComfyUI-Manager",
        "repo": "https://github.com/Comfy-Org/ComfyUI-Manager",
        "license": "GPL-3.0-only",
        "package": "comfyui-manager",
        "available": _COMFYUI_MANAGER_2_AVAILABLE,
        "load_error": _COMFYUI_MANAGER_2_IMPORT_ERROR,
        "capabilities": [
            "is_comfyui_manager_2_available",
            "comfyui_manager_2_memory_add",
            "comfyui_manager_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_comfyui_manager_2_available",
    "comfyui_manager_2_memory_add",
    "comfyui_manager_2_memory_search",
    "comfyui_manager_2_get_info",
]

if _COMFYUI_MANAGER_2_AVAILABLE:
    _logger.info("ComfyUI-Manager integration loaded")
else:
    _logger.debug("ComfyUI-Manager not available - no-op bridge")
