"""cloud-carbon-footprint integration for OKTIMAS.

cloud-carbon-footprint (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloud-carbon-footprint/cloud-carbon-footprint

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_URL',)
_CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_ENDPOINT = _val
        break
_CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_AVAILABLE = bool(_CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_ENDPOINT)
_CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_IMPORT_ERROR = None if _CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cloud-carbon-footprint adapter"
)


_logger = logging.getLogger("oktimas.cloud_carbon_footprint_cloud_carbon_footprint")


def is_cloud_carbon_footprint_cloud_carbon_footprint_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_AVAILABLE


def cloud_carbon_footprint_cloud_carbon_footprint_memory_add(text: str, namespace: str = "cloud_carbon_footprint_cloud_carbon_footprint") -> str:
    """Store a note in the OKTIMAS memory layer under the cloud-carbon-footprint namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cloud_carbon_footprint_cloud_carbon_footprint_memory_search(query: str, namespace: str = "cloud_carbon_footprint_cloud_carbon_footprint", k: int = 3) -> list:
    """Search OKTIMAS memory for cloud-carbon-footprint notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cloud_carbon_footprint_cloud_carbon_footprint_get_info() -> dict:
    """Return cloud-carbon-footprint integration info for discovery/registry."""
    return {
        "name": "cloud-carbon-footprint",
        "repo": "https://github.com/cloud-carbon-footprint/cloud-carbon-footprint",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_AVAILABLE,
        "load_error": _CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cloud_carbon_footprint_cloud_carbon_footprint_available",
            "cloud_carbon_footprint_cloud_carbon_footprint_memory_add",
            "cloud_carbon_footprint_cloud_carbon_footprint_memory_search",
        ],
    }


__all__ = [
    "is_cloud_carbon_footprint_cloud_carbon_footprint_available",
    "cloud_carbon_footprint_cloud_carbon_footprint_memory_add",
    "cloud_carbon_footprint_cloud_carbon_footprint_memory_search",
    "cloud_carbon_footprint_cloud_carbon_footprint_get_info",
]

if _CLOUD_CARBON_FOOTPRINT_CLOUD_CARBON_FOOTPRINT_AVAILABLE:
    _logger.info("cloud-carbon-footprint adapter configured")
else:
    _logger.debug("cloud-carbon-footprint adapter not configured")
