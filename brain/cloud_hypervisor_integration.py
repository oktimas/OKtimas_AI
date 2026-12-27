"""Cloud Hypervisor integration for OKTIMAS.

Cloud Hypervisor (unverified) [366] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloud-hypervisor/cloud-hypervisor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLOUD_HYPERVISOR_URL',)
_CLOUD_HYPERVISOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLOUD_HYPERVISOR_ENDPOINT = _val
        break
_CLOUD_HYPERVISOR_AVAILABLE = bool(_CLOUD_HYPERVISOR_ENDPOINT)
_CLOUD_HYPERVISOR_IMPORT_ERROR = None if _CLOUD_HYPERVISOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cloud Hypervisor adapter"
)


_logger = logging.getLogger("oktimas.cloud_hypervisor")


def is_cloud_hypervisor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLOUD_HYPERVISOR_AVAILABLE


def cloud_hypervisor_memory_add(text: str, namespace: str = "cloud_hypervisor") -> str:
    """Store a note in the OKTIMAS memory layer under the Cloud Hypervisor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cloud_hypervisor_memory_search(query: str, namespace: str = "cloud_hypervisor", k: int = 3) -> list:
    """Search OKTIMAS memory for Cloud Hypervisor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cloud_hypervisor_get_info() -> dict:
    """Return Cloud Hypervisor integration info for discovery/registry."""
    return {
        "name": "Cloud Hypervisor",
        "repo": "https://github.com/cloud-hypervisor/cloud-hypervisor",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLOUD_HYPERVISOR_AVAILABLE,
        "load_error": _CLOUD_HYPERVISOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cloud_hypervisor_available",
            "cloud_hypervisor_memory_add",
            "cloud_hypervisor_memory_search",
        ],
    }


__all__ = [
    "is_cloud_hypervisor_available",
    "cloud_hypervisor_memory_add",
    "cloud_hypervisor_memory_search",
    "cloud_hypervisor_get_info",
]

if _CLOUD_HYPERVISOR_AVAILABLE:
    _logger.info("Cloud Hypervisor adapter configured")
else:
    _logger.debug("Cloud Hypervisor adapter not configured")
