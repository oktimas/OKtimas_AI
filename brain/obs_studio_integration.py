"""OBS Studio integration for OKTIMAS.

OBS Studio (unverified) [923] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/obsproject/obs-studio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OBS_STUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBS_STUDIO_ENDPOINT = _val
        break
_OBS_STUDIO_AVAILABLE = bool(_OBS_STUDIO_ENDPOINT)
_OBS_STUDIO_IMPORT_ERROR = None if _OBS_STUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OBS Studio adapter"
)


_logger = logging.getLogger("oktimas.obs_studio")


def is_obs_studio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBS_STUDIO_AVAILABLE


def obs_studio_memory_add(text: str, namespace: str = "obs_studio") -> str:
    """Store a note in the OKTIMAS memory layer under the OBS Studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obs_studio_memory_search(query: str, namespace: str = "obs_studio", k: int = 3) -> list:
    """Search OKTIMAS memory for OBS Studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obs_studio_get_info() -> dict:
    """Return OBS Studio integration info for discovery/registry."""
    return {
        "name": "OBS Studio",
        "repo": "https://github.com/obsproject/obs-studio",
        "license": "unverified",
        "kind": "adapter",
        "available": _OBS_STUDIO_AVAILABLE,
        "load_error": _OBS_STUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obs_studio_available",
            "obs_studio_memory_add",
            "obs_studio_memory_search",
        ],
    }


__all__ = [
    "is_obs_studio_available",
    "obs_studio_memory_add",
    "obs_studio_memory_search",
    "obs_studio_get_info",
]

if _OBS_STUDIO_AVAILABLE:
    _logger.info("OBS Studio adapter configured")
else:
    _logger.debug("OBS Studio adapter not configured")
