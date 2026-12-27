"""obsproject/obs-websocket integration for OKTIMAS.

obsproject/obs-websocket (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/obsproject/obs-websocket

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OBSPROJECT_OBS_WEBSOCKET_URL',)
_OBSPROJECT_OBS_WEBSOCKET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBSPROJECT_OBS_WEBSOCKET_ENDPOINT = _val
        break
_OBSPROJECT_OBS_WEBSOCKET_AVAILABLE = bool(_OBSPROJECT_OBS_WEBSOCKET_ENDPOINT)
_OBSPROJECT_OBS_WEBSOCKET_IMPORT_ERROR = None if _OBSPROJECT_OBS_WEBSOCKET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the obsproject/obs-websocket adapter"
)


_logger = logging.getLogger("oktimas.obsproject_obs_websocket")


def is_obsproject_obs_websocket_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBSPROJECT_OBS_WEBSOCKET_AVAILABLE


def obsproject_obs_websocket_memory_add(text: str, namespace: str = "obsproject_obs_websocket") -> str:
    """Store a note in the OKTIMAS memory layer under the obsproject/obs-websocket namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obsproject_obs_websocket_memory_search(query: str, namespace: str = "obsproject_obs_websocket", k: int = 3) -> list:
    """Search OKTIMAS memory for obsproject/obs-websocket notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obsproject_obs_websocket_get_info() -> dict:
    """Return obsproject/obs-websocket integration info for discovery/registry."""
    return {
        "name": "obsproject/obs-websocket",
        "repo": "https://github.com/obsproject/obs-websocket",
        "license": "unverified",
        "kind": "adapter",
        "available": _OBSPROJECT_OBS_WEBSOCKET_AVAILABLE,
        "load_error": _OBSPROJECT_OBS_WEBSOCKET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obsproject_obs_websocket_available",
            "obsproject_obs_websocket_memory_add",
            "obsproject_obs_websocket_memory_search",
        ],
    }


__all__ = [
    "is_obsproject_obs_websocket_available",
    "obsproject_obs_websocket_memory_add",
    "obsproject_obs_websocket_memory_search",
    "obsproject_obs_websocket_get_info",
]

if _OBSPROJECT_OBS_WEBSOCKET_AVAILABLE:
    _logger.info("obsproject/obs-websocket adapter configured")
else:
    _logger.debug("obsproject/obs-websocket adapter not configured")
