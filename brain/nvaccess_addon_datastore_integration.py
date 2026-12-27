"""nvaccess/addon-datastore integration for OKTIMAS.

nvaccess/addon-datastore (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nvaccess/addon-datastore

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVACCESS_ADDON_DATASTORE_URL',)
_NVACCESS_ADDON_DATASTORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVACCESS_ADDON_DATASTORE_ENDPOINT = _val
        break
_NVACCESS_ADDON_DATASTORE_AVAILABLE = bool(_NVACCESS_ADDON_DATASTORE_ENDPOINT)
_NVACCESS_ADDON_DATASTORE_IMPORT_ERROR = None if _NVACCESS_ADDON_DATASTORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nvaccess/addon-datastore adapter"
)


_logger = logging.getLogger("oktimas.nvaccess_addon_datastore")


def is_nvaccess_addon_datastore_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVACCESS_ADDON_DATASTORE_AVAILABLE


def nvaccess_addon_datastore_memory_add(text: str, namespace: str = "nvaccess_addon_datastore") -> str:
    """Store a note in the OKTIMAS memory layer under the nvaccess/addon-datastore namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvaccess_addon_datastore_memory_search(query: str, namespace: str = "nvaccess_addon_datastore", k: int = 3) -> list:
    """Search OKTIMAS memory for nvaccess/addon-datastore notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvaccess_addon_datastore_get_info() -> dict:
    """Return nvaccess/addon-datastore integration info for discovery/registry."""
    return {
        "name": "nvaccess/addon-datastore",
        "repo": "https://github.com/nvaccess/addon-datastore",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVACCESS_ADDON_DATASTORE_AVAILABLE,
        "load_error": _NVACCESS_ADDON_DATASTORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvaccess_addon_datastore_available",
            "nvaccess_addon_datastore_memory_add",
            "nvaccess_addon_datastore_memory_search",
        ],
    }


__all__ = [
    "is_nvaccess_addon_datastore_available",
    "nvaccess_addon_datastore_memory_add",
    "nvaccess_addon_datastore_memory_search",
    "nvaccess_addon_datastore_get_info",
]

if _NVACCESS_ADDON_DATASTORE_AVAILABLE:
    _logger.info("nvaccess/addon-datastore adapter configured")
else:
    _logger.debug("nvaccess/addon-datastore adapter not configured")
