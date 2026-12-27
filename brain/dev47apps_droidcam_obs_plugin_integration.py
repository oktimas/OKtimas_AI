"""dev47apps/droidcam-obs-plugin integration for OKTIMAS.

dev47apps/droidcam-obs-plugin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dev47apps/droidcam-obs-plugin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEV47APPS_DROIDCAM_OBS_PLUGIN_URL',)
_DEV47APPS_DROIDCAM_OBS_PLUGIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEV47APPS_DROIDCAM_OBS_PLUGIN_ENDPOINT = _val
        break
_DEV47APPS_DROIDCAM_OBS_PLUGIN_AVAILABLE = bool(_DEV47APPS_DROIDCAM_OBS_PLUGIN_ENDPOINT)
_DEV47APPS_DROIDCAM_OBS_PLUGIN_IMPORT_ERROR = None if _DEV47APPS_DROIDCAM_OBS_PLUGIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dev47apps/droidcam-obs-plugin adapter"
)


_logger = logging.getLogger("oktimas.dev47apps_droidcam_obs_plugin")


def is_dev47apps_droidcam_obs_plugin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEV47APPS_DROIDCAM_OBS_PLUGIN_AVAILABLE


def dev47apps_droidcam_obs_plugin_memory_add(text: str, namespace: str = "dev47apps_droidcam_obs_plugin") -> str:
    """Store a note in the OKTIMAS memory layer under the dev47apps/droidcam-obs-plugin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dev47apps_droidcam_obs_plugin_memory_search(query: str, namespace: str = "dev47apps_droidcam_obs_plugin", k: int = 3) -> list:
    """Search OKTIMAS memory for dev47apps/droidcam-obs-plugin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dev47apps_droidcam_obs_plugin_get_info() -> dict:
    """Return dev47apps/droidcam-obs-plugin integration info for discovery/registry."""
    return {
        "name": "dev47apps/droidcam-obs-plugin",
        "repo": "https://github.com/dev47apps/droidcam-obs-plugin",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEV47APPS_DROIDCAM_OBS_PLUGIN_AVAILABLE,
        "load_error": _DEV47APPS_DROIDCAM_OBS_PLUGIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dev47apps_droidcam_obs_plugin_available",
            "dev47apps_droidcam_obs_plugin_memory_add",
            "dev47apps_droidcam_obs_plugin_memory_search",
        ],
    }


__all__ = [
    "is_dev47apps_droidcam_obs_plugin_available",
    "dev47apps_droidcam_obs_plugin_memory_add",
    "dev47apps_droidcam_obs_plugin_memory_search",
    "dev47apps_droidcam_obs_plugin_get_info",
]

if _DEV47APPS_DROIDCAM_OBS_PLUGIN_AVAILABLE:
    _logger.info("dev47apps/droidcam-obs-plugin adapter configured")
else:
    _logger.debug("dev47apps/droidcam-obs-plugin adapter not configured")
