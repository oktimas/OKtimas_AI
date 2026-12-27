"""nvdaaddons/AddonUpdater integration for OKTIMAS.

nvdaaddons/AddonUpdater (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nvdaaddons/AddonUpdater

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVDAADDONS_ADDONUPDATER_URL',)
_NVDAADDONS_ADDONUPDATER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVDAADDONS_ADDONUPDATER_ENDPOINT = _val
        break
_NVDAADDONS_ADDONUPDATER_AVAILABLE = bool(_NVDAADDONS_ADDONUPDATER_ENDPOINT)
_NVDAADDONS_ADDONUPDATER_IMPORT_ERROR = None if _NVDAADDONS_ADDONUPDATER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nvdaaddons/AddonUpdater adapter"
)


_logger = logging.getLogger("oktimas.nvdaaddons_addonupdater")


def is_nvdaaddons_addonupdater_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVDAADDONS_ADDONUPDATER_AVAILABLE


def nvdaaddons_addonupdater_memory_add(text: str, namespace: str = "nvdaaddons_addonupdater") -> str:
    """Store a note in the OKTIMAS memory layer under the nvdaaddons/AddonUpdater namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvdaaddons_addonupdater_memory_search(query: str, namespace: str = "nvdaaddons_addonupdater", k: int = 3) -> list:
    """Search OKTIMAS memory for nvdaaddons/AddonUpdater notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvdaaddons_addonupdater_get_info() -> dict:
    """Return nvdaaddons/AddonUpdater integration info for discovery/registry."""
    return {
        "name": "nvdaaddons/AddonUpdater",
        "repo": "https://github.com/nvdaaddons/AddonUpdater",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVDAADDONS_ADDONUPDATER_AVAILABLE,
        "load_error": _NVDAADDONS_ADDONUPDATER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvdaaddons_addonupdater_available",
            "nvdaaddons_addonupdater_memory_add",
            "nvdaaddons_addonupdater_memory_search",
        ],
    }


__all__ = [
    "is_nvdaaddons_addonupdater_available",
    "nvdaaddons_addonupdater_memory_add",
    "nvdaaddons_addonupdater_memory_search",
    "nvdaaddons_addonupdater_get_info",
]

if _NVDAADDONS_ADDONUPDATER_AVAILABLE:
    _logger.info("nvdaaddons/AddonUpdater adapter configured")
else:
    _logger.debug("nvdaaddons/AddonUpdater adapter not configured")
