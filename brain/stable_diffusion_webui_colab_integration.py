"""stable-diffusion-webui-colab integration for OKTIMAS.

stable-diffusion-webui-colab (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/camenduru/stable-diffusion-webui-colab

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STABLE_DIFFUSION_WEBUI_COLAB_URL',)
_STABLE_DIFFUSION_WEBUI_COLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STABLE_DIFFUSION_WEBUI_COLAB_ENDPOINT = _val
        break
_STABLE_DIFFUSION_WEBUI_COLAB_AVAILABLE = bool(_STABLE_DIFFUSION_WEBUI_COLAB_ENDPOINT)
_STABLE_DIFFUSION_WEBUI_COLAB_IMPORT_ERROR = None if _STABLE_DIFFUSION_WEBUI_COLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stable-diffusion-webui-colab adapter"
)


_logger = logging.getLogger("oktimas.stable_diffusion_webui_colab")


def is_stable_diffusion_webui_colab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STABLE_DIFFUSION_WEBUI_COLAB_AVAILABLE


def stable_diffusion_webui_colab_memory_add(text: str, namespace: str = "stable_diffusion_webui_colab") -> str:
    """Store a note in the OKTIMAS memory layer under the stable-diffusion-webui-colab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stable_diffusion_webui_colab_memory_search(query: str, namespace: str = "stable_diffusion_webui_colab", k: int = 3) -> list:
    """Search OKTIMAS memory for stable-diffusion-webui-colab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stable_diffusion_webui_colab_get_info() -> dict:
    """Return stable-diffusion-webui-colab integration info for discovery/registry."""
    return {
        "name": "stable-diffusion-webui-colab",
        "repo": "https://github.com/camenduru/stable-diffusion-webui-colab",
        "license": "unverified",
        "kind": "adapter",
        "available": _STABLE_DIFFUSION_WEBUI_COLAB_AVAILABLE,
        "load_error": _STABLE_DIFFUSION_WEBUI_COLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stable_diffusion_webui_colab_available",
            "stable_diffusion_webui_colab_memory_add",
            "stable_diffusion_webui_colab_memory_search",
        ],
    }


__all__ = [
    "is_stable_diffusion_webui_colab_available",
    "stable_diffusion_webui_colab_memory_add",
    "stable_diffusion_webui_colab_memory_search",
    "stable_diffusion_webui_colab_get_info",
]

if _STABLE_DIFFUSION_WEBUI_COLAB_AVAILABLE:
    _logger.info("stable-diffusion-webui-colab adapter configured")
else:
    _logger.debug("stable-diffusion-webui-colab adapter not configured")
