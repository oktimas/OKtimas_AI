"""nvaccess/nvda integration for OKTIMAS.

nvaccess/nvda (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nvaccess/nvda

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVACCESS_NVDA_URL',)
_NVACCESS_NVDA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVACCESS_NVDA_ENDPOINT = _val
        break
_NVACCESS_NVDA_AVAILABLE = bool(_NVACCESS_NVDA_ENDPOINT)
_NVACCESS_NVDA_IMPORT_ERROR = None if _NVACCESS_NVDA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nvaccess/nvda adapter"
)


_logger = logging.getLogger("oktimas.nvaccess_nvda")


def is_nvaccess_nvda_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVACCESS_NVDA_AVAILABLE


def nvaccess_nvda_memory_add(text: str, namespace: str = "nvaccess_nvda") -> str:
    """Store a note in the OKTIMAS memory layer under the nvaccess/nvda namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvaccess_nvda_memory_search(query: str, namespace: str = "nvaccess_nvda", k: int = 3) -> list:
    """Search OKTIMAS memory for nvaccess/nvda notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvaccess_nvda_get_info() -> dict:
    """Return nvaccess/nvda integration info for discovery/registry."""
    return {
        "name": "nvaccess/nvda",
        "repo": "https://github.com/nvaccess/nvda",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVACCESS_NVDA_AVAILABLE,
        "load_error": _NVACCESS_NVDA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvaccess_nvda_available",
            "nvaccess_nvda_memory_add",
            "nvaccess_nvda_memory_search",
        ],
    }


__all__ = [
    "is_nvaccess_nvda_available",
    "nvaccess_nvda_memory_add",
    "nvaccess_nvda_memory_search",
    "nvaccess_nvda_get_info",
]

if _NVACCESS_NVDA_AVAILABLE:
    _logger.info("nvaccess/nvda adapter configured")
else:
    _logger.debug("nvaccess/nvda adapter not configured")
