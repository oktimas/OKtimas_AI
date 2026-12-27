"""ShortGPT integration for OKTIMAS.

ShortGPT (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rayventura/shortgpt

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAYVENTURA_SHORTGPT_URL',)
_RAYVENTURA_SHORTGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAYVENTURA_SHORTGPT_ENDPOINT = _val
        break
_RAYVENTURA_SHORTGPT_AVAILABLE = bool(_RAYVENTURA_SHORTGPT_ENDPOINT)
_RAYVENTURA_SHORTGPT_IMPORT_ERROR = None if _RAYVENTURA_SHORTGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ShortGPT adapter"
)


_logger = logging.getLogger("oktimas.rayventura_shortgpt")


def is_rayventura_shortgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAYVENTURA_SHORTGPT_AVAILABLE


def rayventura_shortgpt_memory_add(text: str, namespace: str = "rayventura_shortgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the ShortGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rayventura_shortgpt_memory_search(query: str, namespace: str = "rayventura_shortgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for ShortGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rayventura_shortgpt_get_info() -> dict:
    """Return ShortGPT integration info for discovery/registry."""
    return {
        "name": "ShortGPT",
        "repo": "https://github.com/rayventura/shortgpt",
        "license": "MIT",
        "kind": "adapter",
        "available": _RAYVENTURA_SHORTGPT_AVAILABLE,
        "load_error": _RAYVENTURA_SHORTGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rayventura_shortgpt_available",
            "rayventura_shortgpt_memory_add",
            "rayventura_shortgpt_memory_search",
        ],
    }


__all__ = [
    "is_rayventura_shortgpt_available",
    "rayventura_shortgpt_memory_add",
    "rayventura_shortgpt_memory_search",
    "rayventura_shortgpt_get_info",
]

if _RAYVENTURA_SHORTGPT_AVAILABLE:
    _logger.info("ShortGPT adapter configured")
else:
    _logger.debug("ShortGPT adapter not configured")
