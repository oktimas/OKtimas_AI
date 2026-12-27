"""Xaymar/obs-StreamFX integration for OKTIMAS.

Xaymar/obs-StreamFX (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Xaymar/obs-StreamFX

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XAYMAR_OBS_STREAMFX_URL',)
_XAYMAR_OBS_STREAMFX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XAYMAR_OBS_STREAMFX_ENDPOINT = _val
        break
_XAYMAR_OBS_STREAMFX_AVAILABLE = bool(_XAYMAR_OBS_STREAMFX_ENDPOINT)
_XAYMAR_OBS_STREAMFX_IMPORT_ERROR = None if _XAYMAR_OBS_STREAMFX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Xaymar/obs-StreamFX adapter"
)


_logger = logging.getLogger("oktimas.xaymar_obs_streamfx")


def is_xaymar_obs_streamfx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XAYMAR_OBS_STREAMFX_AVAILABLE


def xaymar_obs_streamfx_memory_add(text: str, namespace: str = "xaymar_obs_streamfx") -> str:
    """Store a note in the OKTIMAS memory layer under the Xaymar/obs-StreamFX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xaymar_obs_streamfx_memory_search(query: str, namespace: str = "xaymar_obs_streamfx", k: int = 3) -> list:
    """Search OKTIMAS memory for Xaymar/obs-StreamFX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xaymar_obs_streamfx_get_info() -> dict:
    """Return Xaymar/obs-StreamFX integration info for discovery/registry."""
    return {
        "name": "Xaymar/obs-StreamFX",
        "repo": "https://github.com/Xaymar/obs-StreamFX",
        "license": "unverified",
        "kind": "adapter",
        "available": _XAYMAR_OBS_STREAMFX_AVAILABLE,
        "load_error": _XAYMAR_OBS_STREAMFX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xaymar_obs_streamfx_available",
            "xaymar_obs_streamfx_memory_add",
            "xaymar_obs_streamfx_memory_search",
        ],
    }


__all__ = [
    "is_xaymar_obs_streamfx_available",
    "xaymar_obs_streamfx_memory_add",
    "xaymar_obs_streamfx_memory_search",
    "xaymar_obs_streamfx_get_info",
]

if _XAYMAR_OBS_STREAMFX_AVAILABLE:
    _logger.info("Xaymar/obs-StreamFX adapter configured")
else:
    _logger.debug("Xaymar/obs-StreamFX adapter not configured")
