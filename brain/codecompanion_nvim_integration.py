"""codecompanion.nvim integration for OKTIMAS.

codecompanion.nvim (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/olimorris/codecompanion.nvim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODECOMPANION_NVIM_URL',)
_CODECOMPANION_NVIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODECOMPANION_NVIM_ENDPOINT = _val
        break
_CODECOMPANION_NVIM_AVAILABLE = bool(_CODECOMPANION_NVIM_ENDPOINT)
_CODECOMPANION_NVIM_IMPORT_ERROR = None if _CODECOMPANION_NVIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the codecompanion.nvim adapter"
)


_logger = logging.getLogger("oktimas.codecompanion_nvim")


def is_codecompanion_nvim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODECOMPANION_NVIM_AVAILABLE


def codecompanion_nvim_memory_add(text: str, namespace: str = "codecompanion_nvim") -> str:
    """Store a note in the OKTIMAS memory layer under the codecompanion.nvim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codecompanion_nvim_memory_search(query: str, namespace: str = "codecompanion_nvim", k: int = 3) -> list:
    """Search OKTIMAS memory for codecompanion.nvim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codecompanion_nvim_get_info() -> dict:
    """Return codecompanion.nvim integration info for discovery/registry."""
    return {
        "name": "codecompanion.nvim",
        "repo": "https://github.com/olimorris/codecompanion.nvim",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODECOMPANION_NVIM_AVAILABLE,
        "load_error": _CODECOMPANION_NVIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codecompanion_nvim_available",
            "codecompanion_nvim_memory_add",
            "codecompanion_nvim_memory_search",
        ],
    }


__all__ = [
    "is_codecompanion_nvim_available",
    "codecompanion_nvim_memory_add",
    "codecompanion_nvim_memory_search",
    "codecompanion_nvim_get_info",
]

if _CODECOMPANION_NVIM_AVAILABLE:
    _logger.info("codecompanion.nvim adapter configured")
else:
    _logger.debug("codecompanion.nvim adapter not configured")
