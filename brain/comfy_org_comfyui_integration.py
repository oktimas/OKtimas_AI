"""ComfyUI integration for OKTIMAS.

ComfyUI (license GPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/comfy-org/comfyui

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMFY_ORG_COMFYUI_URL',)
_COMFY_ORG_COMFYUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMFY_ORG_COMFYUI_ENDPOINT = _val
        break
_COMFY_ORG_COMFYUI_AVAILABLE = bool(_COMFY_ORG_COMFYUI_ENDPOINT)
_COMFY_ORG_COMFYUI_IMPORT_ERROR = None if _COMFY_ORG_COMFYUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ComfyUI adapter"
)


_logger = logging.getLogger("oktimas.comfy_org_comfyui")


def is_comfy_org_comfyui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMFY_ORG_COMFYUI_AVAILABLE


def comfy_org_comfyui_memory_add(text: str, namespace: str = "comfy_org_comfyui") -> str:
    """Store a note in the OKTIMAS memory layer under the ComfyUI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def comfy_org_comfyui_memory_search(query: str, namespace: str = "comfy_org_comfyui", k: int = 3) -> list:
    """Search OKTIMAS memory for ComfyUI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def comfy_org_comfyui_get_info() -> dict:
    """Return ComfyUI integration info for discovery/registry."""
    return {
        "name": "ComfyUI",
        "repo": "https://github.com/comfy-org/comfyui",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _COMFY_ORG_COMFYUI_AVAILABLE,
        "load_error": _COMFY_ORG_COMFYUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_comfy_org_comfyui_available",
            "comfy_org_comfyui_memory_add",
            "comfy_org_comfyui_memory_search",
        ],
    }


__all__ = [
    "is_comfy_org_comfyui_available",
    "comfy_org_comfyui_memory_add",
    "comfy_org_comfyui_memory_search",
    "comfy_org_comfyui_get_info",
]

if _COMFY_ORG_COMFYUI_AVAILABLE:
    _logger.info("ComfyUI adapter configured")
else:
    _logger.debug("ComfyUI adapter not configured")
