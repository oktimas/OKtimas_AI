"""ComfyUI-Copilot integration for OKTIMAS.

ComfyUI-Copilot (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ath-maas/comfyui-copilot

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ATH_MAAS_COMFYUI_COPILOT_URL',)
_ATH_MAAS_COMFYUI_COPILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ATH_MAAS_COMFYUI_COPILOT_ENDPOINT = _val
        break
_ATH_MAAS_COMFYUI_COPILOT_AVAILABLE = bool(_ATH_MAAS_COMFYUI_COPILOT_ENDPOINT)
_ATH_MAAS_COMFYUI_COPILOT_IMPORT_ERROR = None if _ATH_MAAS_COMFYUI_COPILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ComfyUI-Copilot adapter"
)


_logger = logging.getLogger("oktimas.ath_maas_comfyui_copilot")


def is_ath_maas_comfyui_copilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ATH_MAAS_COMFYUI_COPILOT_AVAILABLE


def ath_maas_comfyui_copilot_memory_add(text: str, namespace: str = "ath_maas_comfyui_copilot") -> str:
    """Store a note in the OKTIMAS memory layer under the ComfyUI-Copilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ath_maas_comfyui_copilot_memory_search(query: str, namespace: str = "ath_maas_comfyui_copilot", k: int = 3) -> list:
    """Search OKTIMAS memory for ComfyUI-Copilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ath_maas_comfyui_copilot_get_info() -> dict:
    """Return ComfyUI-Copilot integration info for discovery/registry."""
    return {
        "name": "ComfyUI-Copilot",
        "repo": "https://github.com/ath-maas/comfyui-copilot",
        "license": "MIT",
        "kind": "adapter",
        "available": _ATH_MAAS_COMFYUI_COPILOT_AVAILABLE,
        "load_error": _ATH_MAAS_COMFYUI_COPILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ath_maas_comfyui_copilot_available",
            "ath_maas_comfyui_copilot_memory_add",
            "ath_maas_comfyui_copilot_memory_search",
        ],
    }


__all__ = [
    "is_ath_maas_comfyui_copilot_available",
    "ath_maas_comfyui_copilot_memory_add",
    "ath_maas_comfyui_copilot_memory_search",
    "ath_maas_comfyui_copilot_get_info",
]

if _ATH_MAAS_COMFYUI_COPILOT_AVAILABLE:
    _logger.info("ComfyUI-Copilot adapter configured")
else:
    _logger.debug("ComfyUI-Copilot adapter not configured")
