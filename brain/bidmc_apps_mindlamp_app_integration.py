"""BIDMC-Apps/mindLAMP-app integration for OKTIMAS.

BIDMC-Apps/mindLAMP-app (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bidmc-apps/mindlamp-app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIDMC_APPS_MINDLAMP_APP_URL',)
_BIDMC_APPS_MINDLAMP_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIDMC_APPS_MINDLAMP_APP_ENDPOINT = _val
        break
_BIDMC_APPS_MINDLAMP_APP_AVAILABLE = bool(_BIDMC_APPS_MINDLAMP_APP_ENDPOINT)
_BIDMC_APPS_MINDLAMP_APP_IMPORT_ERROR = None if _BIDMC_APPS_MINDLAMP_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BIDMC-Apps/mindLAMP-app adapter"
)


_logger = logging.getLogger("oktimas.bidmc_apps_mindlamp_app")


def is_bidmc_apps_mindlamp_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIDMC_APPS_MINDLAMP_APP_AVAILABLE


def bidmc_apps_mindlamp_app_memory_add(text: str, namespace: str = "bidmc_apps_mindlamp_app") -> str:
    """Store a note in the OKTIMAS memory layer under the BIDMC-Apps/mindLAMP-app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bidmc_apps_mindlamp_app_memory_search(query: str, namespace: str = "bidmc_apps_mindlamp_app", k: int = 3) -> list:
    """Search OKTIMAS memory for BIDMC-Apps/mindLAMP-app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bidmc_apps_mindlamp_app_get_info() -> dict:
    """Return BIDMC-Apps/mindLAMP-app integration info for discovery/registry."""
    return {
        "name": "BIDMC-Apps/mindLAMP-app",
        "repo": "https://github.com/bidmc-apps/mindlamp-app",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIDMC_APPS_MINDLAMP_APP_AVAILABLE,
        "load_error": _BIDMC_APPS_MINDLAMP_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bidmc_apps_mindlamp_app_available",
            "bidmc_apps_mindlamp_app_memory_add",
            "bidmc_apps_mindlamp_app_memory_search",
        ],
    }


__all__ = [
    "is_bidmc_apps_mindlamp_app_available",
    "bidmc_apps_mindlamp_app_memory_add",
    "bidmc_apps_mindlamp_app_memory_search",
    "bidmc_apps_mindlamp_app_get_info",
]

if _BIDMC_APPS_MINDLAMP_APP_AVAILABLE:
    _logger.info("BIDMC-Apps/mindLAMP-app adapter configured")
else:
    _logger.debug("BIDMC-Apps/mindLAMP-app adapter not configured")
