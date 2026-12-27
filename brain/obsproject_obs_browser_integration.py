"""obsproject/obs-browser integration for OKTIMAS.

obsproject/obs-browser (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/obsproject/obs-browser

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OBSPROJECT_OBS_BROWSER_URL',)
_OBSPROJECT_OBS_BROWSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBSPROJECT_OBS_BROWSER_ENDPOINT = _val
        break
_OBSPROJECT_OBS_BROWSER_AVAILABLE = bool(_OBSPROJECT_OBS_BROWSER_ENDPOINT)
_OBSPROJECT_OBS_BROWSER_IMPORT_ERROR = None if _OBSPROJECT_OBS_BROWSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the obsproject/obs-browser adapter"
)


_logger = logging.getLogger("oktimas.obsproject_obs_browser")


def is_obsproject_obs_browser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBSPROJECT_OBS_BROWSER_AVAILABLE


def obsproject_obs_browser_memory_add(text: str, namespace: str = "obsproject_obs_browser") -> str:
    """Store a note in the OKTIMAS memory layer under the obsproject/obs-browser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obsproject_obs_browser_memory_search(query: str, namespace: str = "obsproject_obs_browser", k: int = 3) -> list:
    """Search OKTIMAS memory for obsproject/obs-browser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obsproject_obs_browser_get_info() -> dict:
    """Return obsproject/obs-browser integration info for discovery/registry."""
    return {
        "name": "obsproject/obs-browser",
        "repo": "https://github.com/obsproject/obs-browser",
        "license": "unverified",
        "kind": "adapter",
        "available": _OBSPROJECT_OBS_BROWSER_AVAILABLE,
        "load_error": _OBSPROJECT_OBS_BROWSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obsproject_obs_browser_available",
            "obsproject_obs_browser_memory_add",
            "obsproject_obs_browser_memory_search",
        ],
    }


__all__ = [
    "is_obsproject_obs_browser_available",
    "obsproject_obs_browser_memory_add",
    "obsproject_obs_browser_memory_search",
    "obsproject_obs_browser_get_info",
]

if _OBSPROJECT_OBS_BROWSER_AVAILABLE:
    _logger.info("obsproject/obs-browser adapter configured")
else:
    _logger.debug("obsproject/obs-browser adapter not configured")
