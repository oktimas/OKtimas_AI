"""opencode.nvim integration for OKTIMAS.

opencode.nvim (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nickjvandyke/opencode.nvim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCODE_NVIM_URL',)
_OPENCODE_NVIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCODE_NVIM_ENDPOINT = _val
        break
_OPENCODE_NVIM_AVAILABLE = bool(_OPENCODE_NVIM_ENDPOINT)
_OPENCODE_NVIM_IMPORT_ERROR = None if _OPENCODE_NVIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opencode.nvim adapter"
)


_logger = logging.getLogger("oktimas.opencode_nvim")


def is_opencode_nvim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCODE_NVIM_AVAILABLE


def opencode_nvim_memory_add(text: str, namespace: str = "opencode_nvim") -> str:
    """Store a note in the OKTIMAS memory layer under the opencode.nvim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencode_nvim_memory_search(query: str, namespace: str = "opencode_nvim", k: int = 3) -> list:
    """Search OKTIMAS memory for opencode.nvim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencode_nvim_get_info() -> dict:
    """Return opencode.nvim integration info for discovery/registry."""
    return {
        "name": "opencode.nvim",
        "repo": "https://github.com/nickjvandyke/opencode.nvim",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCODE_NVIM_AVAILABLE,
        "load_error": _OPENCODE_NVIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencode_nvim_available",
            "opencode_nvim_memory_add",
            "opencode_nvim_memory_search",
        ],
    }


__all__ = [
    "is_opencode_nvim_available",
    "opencode_nvim_memory_add",
    "opencode_nvim_memory_search",
    "opencode_nvim_get_info",
]

if _OPENCODE_NVIM_AVAILABLE:
    _logger.info("opencode.nvim adapter configured")
else:
    _logger.debug("opencode.nvim adapter not configured")
