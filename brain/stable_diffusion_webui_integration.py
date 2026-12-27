"""AUTOMATIC1111/stable-diffusion-webui integration for OKTIMAS.

AUTOMATIC1111/stable-diffusion-webui (AGPL-3.0) [1649] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AUTOMATIC1111/stable-diffusion-webui

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STABLE_DIFFUSION_WEBUI_URL',)
_STABLE_DIFFUSION_WEBUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STABLE_DIFFUSION_WEBUI_ENDPOINT = _val
        break
_STABLE_DIFFUSION_WEBUI_AVAILABLE = bool(_STABLE_DIFFUSION_WEBUI_ENDPOINT)
_STABLE_DIFFUSION_WEBUI_IMPORT_ERROR = None if _STABLE_DIFFUSION_WEBUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AUTOMATIC1111/stable-diffusion-webui adapter"
)


_logger = logging.getLogger("oktimas.stable_diffusion_webui")


def is_stable_diffusion_webui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STABLE_DIFFUSION_WEBUI_AVAILABLE


def stable_diffusion_webui_memory_add(text: str, namespace: str = "stable_diffusion_webui") -> str:
    """Store a note in the OKTIMAS memory layer under the AUTOMATIC1111/stable-diffusion-webui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stable_diffusion_webui_memory_search(query: str, namespace: str = "stable_diffusion_webui", k: int = 3) -> list:
    """Search OKTIMAS memory for AUTOMATIC1111/stable-diffusion-webui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stable_diffusion_webui_get_info() -> dict:
    """Return AUTOMATIC1111/stable-diffusion-webui integration info for discovery/registry."""
    return {
        "name": "AUTOMATIC1111/stable-diffusion-webui",
        "repo": "https://github.com/AUTOMATIC1111/stable-diffusion-webui",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _STABLE_DIFFUSION_WEBUI_AVAILABLE,
        "load_error": _STABLE_DIFFUSION_WEBUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stable_diffusion_webui_available",
            "stable_diffusion_webui_memory_add",
            "stable_diffusion_webui_memory_search",
        ],
    }


__all__ = [
    "is_stable_diffusion_webui_available",
    "stable_diffusion_webui_memory_add",
    "stable_diffusion_webui_memory_search",
    "stable_diffusion_webui_get_info",
]

if _STABLE_DIFFUSION_WEBUI_AVAILABLE:
    _logger.info("AUTOMATIC1111/stable-diffusion-webui adapter configured")
else:
    _logger.debug("AUTOMATIC1111/stable-diffusion-webui adapter not configured")
