"""dashboard-icons integration for OKTIMAS.

dashboard-icons (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/homarr-labs/dashboard-icons

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DASHBOARD_ICONS_URL',)
_DASHBOARD_ICONS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DASHBOARD_ICONS_ENDPOINT = _val
        break
_DASHBOARD_ICONS_AVAILABLE = bool(_DASHBOARD_ICONS_ENDPOINT)
_DASHBOARD_ICONS_IMPORT_ERROR = None if _DASHBOARD_ICONS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dashboard-icons adapter"
)


_logger = logging.getLogger("oktimas.dashboard_icons")


def is_dashboard_icons_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DASHBOARD_ICONS_AVAILABLE


def dashboard_icons_memory_add(text: str, namespace: str = "dashboard_icons") -> str:
    """Store a note in the OKTIMAS memory layer under the dashboard-icons namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dashboard_icons_memory_search(query: str, namespace: str = "dashboard_icons", k: int = 3) -> list:
    """Search OKTIMAS memory for dashboard-icons notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dashboard_icons_get_info() -> dict:
    """Return dashboard-icons integration info for discovery/registry."""
    return {
        "name": "dashboard-icons",
        "repo": "https://github.com/homarr-labs/dashboard-icons",
        "license": "unverified",
        "kind": "adapter",
        "available": _DASHBOARD_ICONS_AVAILABLE,
        "load_error": _DASHBOARD_ICONS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dashboard_icons_available",
            "dashboard_icons_memory_add",
            "dashboard_icons_memory_search",
        ],
    }


__all__ = [
    "is_dashboard_icons_available",
    "dashboard_icons_memory_add",
    "dashboard_icons_memory_search",
    "dashboard_icons_get_info",
]

if _DASHBOARD_ICONS_AVAILABLE:
    _logger.info("dashboard-icons adapter configured")
else:
    _logger.debug("dashboard-icons adapter not configured")
