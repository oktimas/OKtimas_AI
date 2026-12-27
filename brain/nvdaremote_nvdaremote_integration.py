"""NVDARemote/NVDARemote integration for OKTIMAS.

NVDARemote/NVDARemote (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVDARemote/NVDARemote

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVDAREMOTE_NVDAREMOTE_URL',)
_NVDAREMOTE_NVDAREMOTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVDAREMOTE_NVDAREMOTE_ENDPOINT = _val
        break
_NVDAREMOTE_NVDAREMOTE_AVAILABLE = bool(_NVDAREMOTE_NVDAREMOTE_ENDPOINT)
_NVDAREMOTE_NVDAREMOTE_IMPORT_ERROR = None if _NVDAREMOTE_NVDAREMOTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NVDARemote/NVDARemote adapter"
)


_logger = logging.getLogger("oktimas.nvdaremote_nvdaremote")


def is_nvdaremote_nvdaremote_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVDAREMOTE_NVDAREMOTE_AVAILABLE


def nvdaremote_nvdaremote_memory_add(text: str, namespace: str = "nvdaremote_nvdaremote") -> str:
    """Store a note in the OKTIMAS memory layer under the NVDARemote/NVDARemote namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvdaremote_nvdaremote_memory_search(query: str, namespace: str = "nvdaremote_nvdaremote", k: int = 3) -> list:
    """Search OKTIMAS memory for NVDARemote/NVDARemote notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvdaremote_nvdaremote_get_info() -> dict:
    """Return NVDARemote/NVDARemote integration info for discovery/registry."""
    return {
        "name": "NVDARemote/NVDARemote",
        "repo": "https://github.com/NVDARemote/NVDARemote",
        "license": "unverified",
        "kind": "adapter",
        "available": _NVDAREMOTE_NVDAREMOTE_AVAILABLE,
        "load_error": _NVDAREMOTE_NVDAREMOTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvdaremote_nvdaremote_available",
            "nvdaremote_nvdaremote_memory_add",
            "nvdaremote_nvdaremote_memory_search",
        ],
    }


__all__ = [
    "is_nvdaremote_nvdaremote_available",
    "nvdaremote_nvdaremote_memory_add",
    "nvdaremote_nvdaremote_memory_search",
    "nvdaremote_nvdaremote_get_info",
]

if _NVDAREMOTE_NVDAREMOTE_AVAILABLE:
    _logger.info("NVDARemote/NVDARemote adapter configured")
else:
    _logger.debug("NVDARemote/NVDARemote adapter not configured")
