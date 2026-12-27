"""stable-diffusion-webui integration for OKTIMAS.

stable-diffusion-webui (license AGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/automatic1111/stable-diffusion-webui

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_URL',)
_AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_ENDPOINT = _val
        break
_AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_AVAILABLE = bool(_AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_ENDPOINT)
_AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_IMPORT_ERROR = None if _AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stable-diffusion-webui adapter"
)


_logger = logging.getLogger("oktimas.automatic1111_stable_diffusion_webui")


def is_automatic1111_stable_diffusion_webui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_AVAILABLE


def automatic1111_stable_diffusion_webui_memory_add(text: str, namespace: str = "automatic1111_stable_diffusion_webui") -> str:
    """Store a note in the OKTIMAS memory layer under the stable-diffusion-webui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def automatic1111_stable_diffusion_webui_memory_search(query: str, namespace: str = "automatic1111_stable_diffusion_webui", k: int = 3) -> list:
    """Search OKTIMAS memory for stable-diffusion-webui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def automatic1111_stable_diffusion_webui_get_info() -> dict:
    """Return stable-diffusion-webui integration info for discovery/registry."""
    return {
        "name": "stable-diffusion-webui",
        "repo": "https://github.com/automatic1111/stable-diffusion-webui",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_AVAILABLE,
        "load_error": _AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_automatic1111_stable_diffusion_webui_available",
            "automatic1111_stable_diffusion_webui_memory_add",
            "automatic1111_stable_diffusion_webui_memory_search",
        ],
    }


__all__ = [
    "is_automatic1111_stable_diffusion_webui_available",
    "automatic1111_stable_diffusion_webui_memory_add",
    "automatic1111_stable_diffusion_webui_memory_search",
    "automatic1111_stable_diffusion_webui_get_info",
]

if _AUTOMATIC1111_STABLE_DIFFUSION_WEBUI_AVAILABLE:
    _logger.info("stable-diffusion-webui adapter configured")
else:
    _logger.debug("stable-diffusion-webui adapter not configured")
