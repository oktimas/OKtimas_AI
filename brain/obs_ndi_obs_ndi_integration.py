"""obs-ndi/obs-ndi integration for OKTIMAS.

obs-ndi/obs-ndi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/obs-ndi/obs-ndi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OBS_NDI_OBS_NDI_URL',)
_OBS_NDI_OBS_NDI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBS_NDI_OBS_NDI_ENDPOINT = _val
        break
_OBS_NDI_OBS_NDI_AVAILABLE = bool(_OBS_NDI_OBS_NDI_ENDPOINT)
_OBS_NDI_OBS_NDI_IMPORT_ERROR = None if _OBS_NDI_OBS_NDI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the obs-ndi/obs-ndi adapter"
)


_logger = logging.getLogger("oktimas.obs_ndi_obs_ndi")


def is_obs_ndi_obs_ndi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBS_NDI_OBS_NDI_AVAILABLE


def obs_ndi_obs_ndi_memory_add(text: str, namespace: str = "obs_ndi_obs_ndi") -> str:
    """Store a note in the OKTIMAS memory layer under the obs-ndi/obs-ndi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obs_ndi_obs_ndi_memory_search(query: str, namespace: str = "obs_ndi_obs_ndi", k: int = 3) -> list:
    """Search OKTIMAS memory for obs-ndi/obs-ndi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obs_ndi_obs_ndi_get_info() -> dict:
    """Return obs-ndi/obs-ndi integration info for discovery/registry."""
    return {
        "name": "obs-ndi/obs-ndi",
        "repo": "https://github.com/obs-ndi/obs-ndi",
        "license": "unverified",
        "kind": "adapter",
        "available": _OBS_NDI_OBS_NDI_AVAILABLE,
        "load_error": _OBS_NDI_OBS_NDI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obs_ndi_obs_ndi_available",
            "obs_ndi_obs_ndi_memory_add",
            "obs_ndi_obs_ndi_memory_search",
        ],
    }


__all__ = [
    "is_obs_ndi_obs_ndi_available",
    "obs_ndi_obs_ndi_memory_add",
    "obs_ndi_obs_ndi_memory_search",
    "obs_ndi_obs_ndi_get_info",
]

if _OBS_NDI_OBS_NDI_AVAILABLE:
    _logger.info("obs-ndi/obs-ndi adapter configured")
else:
    _logger.debug("obs-ndi/obs-ndi adapter not configured")
