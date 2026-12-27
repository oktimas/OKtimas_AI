"""ComfyUI integration for OKTIMAS.

ComfyUI (unverified) [1400] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Comfy-Org/ComfyUI

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COMFYUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMFYUI_ENDPOINT = _val
        break
_COMFYUI_AVAILABLE = bool(_COMFYUI_ENDPOINT)
_COMFYUI_IMPORT_ERROR = None if _COMFYUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ComfyUI adapter"
)


_logger = logging.getLogger("oktimas.comfyui")


def is_comfyui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMFYUI_AVAILABLE


def comfyui_memory_add(text: str, namespace: str = "comfyui") -> str:
    """Store a note in the OKTIMAS memory layer under the ComfyUI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def comfyui_memory_search(query: str, namespace: str = "comfyui", k: int = 3) -> list:
    """Search OKTIMAS memory for ComfyUI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def comfyui_get_info() -> dict:
    """Return ComfyUI integration info for discovery/registry."""
    return {
        "name": "ComfyUI",
        "repo": "https://github.com/Comfy-Org/ComfyUI",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMFYUI_AVAILABLE,
        "load_error": _COMFYUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_comfyui_available",
            "comfyui_memory_add",
            "comfyui_memory_search",
        ],
    }


__all__ = [
    "is_comfyui_available",
    "comfyui_memory_add",
    "comfyui_memory_search",
    "comfyui_get_info",
]

if _COMFYUI_AVAILABLE:
    _logger.info("ComfyUI adapter configured")
else:
    _logger.debug("ComfyUI adapter not configured")
