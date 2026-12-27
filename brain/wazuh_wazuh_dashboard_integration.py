"""wazuh/wazuh-dashboard integration for OKTIMAS.

wazuh/wazuh-dashboard (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wazuh/wazuh-dashboard

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAZUH_WAZUH_DASHBOARD_URL',)
_WAZUH_WAZUH_DASHBOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAZUH_WAZUH_DASHBOARD_ENDPOINT = _val
        break
_WAZUH_WAZUH_DASHBOARD_AVAILABLE = bool(_WAZUH_WAZUH_DASHBOARD_ENDPOINT)
_WAZUH_WAZUH_DASHBOARD_IMPORT_ERROR = None if _WAZUH_WAZUH_DASHBOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wazuh/wazuh-dashboard adapter"
)


_logger = logging.getLogger("oktimas.wazuh_wazuh_dashboard")


def is_wazuh_wazuh_dashboard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAZUH_WAZUH_DASHBOARD_AVAILABLE


def wazuh_wazuh_dashboard_memory_add(text: str, namespace: str = "wazuh_wazuh_dashboard") -> str:
    """Store a note in the OKTIMAS memory layer under the wazuh/wazuh-dashboard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wazuh_wazuh_dashboard_memory_search(query: str, namespace: str = "wazuh_wazuh_dashboard", k: int = 3) -> list:
    """Search OKTIMAS memory for wazuh/wazuh-dashboard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wazuh_wazuh_dashboard_get_info() -> dict:
    """Return wazuh/wazuh-dashboard integration info for discovery/registry."""
    return {
        "name": "wazuh/wazuh-dashboard",
        "repo": "https://github.com/wazuh/wazuh-dashboard",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAZUH_WAZUH_DASHBOARD_AVAILABLE,
        "load_error": _WAZUH_WAZUH_DASHBOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wazuh_wazuh_dashboard_available",
            "wazuh_wazuh_dashboard_memory_add",
            "wazuh_wazuh_dashboard_memory_search",
        ],
    }


__all__ = [
    "is_wazuh_wazuh_dashboard_available",
    "wazuh_wazuh_dashboard_memory_add",
    "wazuh_wazuh_dashboard_memory_search",
    "wazuh_wazuh_dashboard_get_info",
]

if _WAZUH_WAZUH_DASHBOARD_AVAILABLE:
    _logger.info("wazuh/wazuh-dashboard adapter configured")
else:
    _logger.debug("wazuh/wazuh-dashboard adapter not configured")
