"""OpenWaterAnalytics/EPANET integration for OKTIMAS.

OpenWaterAnalytics/EPANET (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenWaterAnalytics/EPANET

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWATERANALYTICS_EPANET_URL',)
_OPENWATERANALYTICS_EPANET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWATERANALYTICS_EPANET_ENDPOINT = _val
        break
_OPENWATERANALYTICS_EPANET_AVAILABLE = bool(_OPENWATERANALYTICS_EPANET_ENDPOINT)
_OPENWATERANALYTICS_EPANET_IMPORT_ERROR = None if _OPENWATERANALYTICS_EPANET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenWaterAnalytics/EPANET adapter"
)


_logger = logging.getLogger("oktimas.openwateranalytics_epanet")


def is_openwateranalytics_epanet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWATERANALYTICS_EPANET_AVAILABLE


def openwateranalytics_epanet_memory_add(text: str, namespace: str = "openwateranalytics_epanet") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenWaterAnalytics/EPANET namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwateranalytics_epanet_memory_search(query: str, namespace: str = "openwateranalytics_epanet", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenWaterAnalytics/EPANET notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwateranalytics_epanet_get_info() -> dict:
    """Return OpenWaterAnalytics/EPANET integration info for discovery/registry."""
    return {
        "name": "OpenWaterAnalytics/EPANET",
        "repo": "https://github.com/OpenWaterAnalytics/EPANET",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWATERANALYTICS_EPANET_AVAILABLE,
        "load_error": _OPENWATERANALYTICS_EPANET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwateranalytics_epanet_available",
            "openwateranalytics_epanet_memory_add",
            "openwateranalytics_epanet_memory_search",
        ],
    }


__all__ = [
    "is_openwateranalytics_epanet_available",
    "openwateranalytics_epanet_memory_add",
    "openwateranalytics_epanet_memory_search",
    "openwateranalytics_epanet_get_info",
]

if _OPENWATERANALYTICS_EPANET_AVAILABLE:
    _logger.info("OpenWaterAnalytics/EPANET adapter configured")
else:
    _logger.debug("OpenWaterAnalytics/EPANET adapter not configured")
