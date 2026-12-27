"""Stable Diffusion integration for OKTIMAS.

Stable Diffusion (unverified) [913] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Stability-AI/stablediffusion

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_STABLEDIFFUSION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STABLEDIFFUSION_ENDPOINT = _val
        break
_STABLEDIFFUSION_AVAILABLE = bool(_STABLEDIFFUSION_ENDPOINT)
_STABLEDIFFUSION_IMPORT_ERROR = None if _STABLEDIFFUSION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Stable Diffusion adapter"
)


_logger = logging.getLogger("oktimas.stablediffusion")


def is_stablediffusion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STABLEDIFFUSION_AVAILABLE


def stablediffusion_memory_add(text: str, namespace: str = "stablediffusion") -> str:
    """Store a note in the OKTIMAS memory layer under the Stable Diffusion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stablediffusion_memory_search(query: str, namespace: str = "stablediffusion", k: int = 3) -> list:
    """Search OKTIMAS memory for Stable Diffusion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stablediffusion_get_info() -> dict:
    """Return Stable Diffusion integration info for discovery/registry."""
    return {
        "name": "Stable Diffusion",
        "repo": "https://github.com/Stability-AI/stablediffusion",
        "license": "unverified",
        "kind": "adapter",
        "available": _STABLEDIFFUSION_AVAILABLE,
        "load_error": _STABLEDIFFUSION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stablediffusion_available",
            "stablediffusion_memory_add",
            "stablediffusion_memory_search",
        ],
    }


__all__ = [
    "is_stablediffusion_available",
    "stablediffusion_memory_add",
    "stablediffusion_memory_search",
    "stablediffusion_get_info",
]

if _STABLEDIFFUSION_AVAILABLE:
    _logger.info("Stable Diffusion adapter configured")
else:
    _logger.debug("Stable Diffusion adapter not configured")
