"""MiniCPM-o integration for OKTIMAS.

MiniCPM-o (unverified) [82] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenBMB/MiniCPM-V

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINICPM_O_URL',)
_MINICPM_O_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINICPM_O_ENDPOINT = _val
        break
_MINICPM_O_AVAILABLE = bool(_MINICPM_O_ENDPOINT)
_MINICPM_O_IMPORT_ERROR = None if _MINICPM_O_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MiniCPM-o adapter"
)


_logger = logging.getLogger("oktimas.minicpm_o")


def is_minicpm_o_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINICPM_O_AVAILABLE


def minicpm_o_memory_add(text: str, namespace: str = "minicpm_o") -> str:
    """Store a note in the OKTIMAS memory layer under the MiniCPM-o namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def minicpm_o_memory_search(query: str, namespace: str = "minicpm_o", k: int = 3) -> list:
    """Search OKTIMAS memory for MiniCPM-o notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def minicpm_o_get_info() -> dict:
    """Return MiniCPM-o integration info for discovery/registry."""
    return {
        "name": "MiniCPM-o",
        "repo": "https://github.com/OpenBMB/MiniCPM-V",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINICPM_O_AVAILABLE,
        "load_error": _MINICPM_O_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_minicpm_o_available",
            "minicpm_o_memory_add",
            "minicpm_o_memory_search",
        ],
    }


__all__ = [
    "is_minicpm_o_available",
    "minicpm_o_memory_add",
    "minicpm_o_memory_search",
    "minicpm_o_get_info",
]

if _MINICPM_O_AVAILABLE:
    _logger.info("MiniCPM-o adapter configured")
else:
    _logger.debug("MiniCPM-o adapter not configured")
