"""norihiro/obs-face-tracker integration for OKTIMAS.

norihiro/obs-face-tracker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/norihiro/obs-face-tracker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NORIHIRO_OBS_FACE_TRACKER_URL',)
_NORIHIRO_OBS_FACE_TRACKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NORIHIRO_OBS_FACE_TRACKER_ENDPOINT = _val
        break
_NORIHIRO_OBS_FACE_TRACKER_AVAILABLE = bool(_NORIHIRO_OBS_FACE_TRACKER_ENDPOINT)
_NORIHIRO_OBS_FACE_TRACKER_IMPORT_ERROR = None if _NORIHIRO_OBS_FACE_TRACKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the norihiro/obs-face-tracker adapter"
)


_logger = logging.getLogger("oktimas.norihiro_obs_face_tracker")


def is_norihiro_obs_face_tracker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NORIHIRO_OBS_FACE_TRACKER_AVAILABLE


def norihiro_obs_face_tracker_memory_add(text: str, namespace: str = "norihiro_obs_face_tracker") -> str:
    """Store a note in the OKTIMAS memory layer under the norihiro/obs-face-tracker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def norihiro_obs_face_tracker_memory_search(query: str, namespace: str = "norihiro_obs_face_tracker", k: int = 3) -> list:
    """Search OKTIMAS memory for norihiro/obs-face-tracker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def norihiro_obs_face_tracker_get_info() -> dict:
    """Return norihiro/obs-face-tracker integration info for discovery/registry."""
    return {
        "name": "norihiro/obs-face-tracker",
        "repo": "https://github.com/norihiro/obs-face-tracker",
        "license": "unverified",
        "kind": "adapter",
        "available": _NORIHIRO_OBS_FACE_TRACKER_AVAILABLE,
        "load_error": _NORIHIRO_OBS_FACE_TRACKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_norihiro_obs_face_tracker_available",
            "norihiro_obs_face_tracker_memory_add",
            "norihiro_obs_face_tracker_memory_search",
        ],
    }


__all__ = [
    "is_norihiro_obs_face_tracker_available",
    "norihiro_obs_face_tracker_memory_add",
    "norihiro_obs_face_tracker_memory_search",
    "norihiro_obs_face_tracker_get_info",
]

if _NORIHIRO_OBS_FACE_TRACKER_AVAILABLE:
    _logger.info("norihiro/obs-face-tracker adapter configured")
else:
    _logger.debug("norihiro/obs-face-tracker adapter not configured")
