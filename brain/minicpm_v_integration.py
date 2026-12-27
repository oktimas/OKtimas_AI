"""MiniCPM-V integration for OKTIMAS.

MiniCPM-V (unverified) [909] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenBMB/MiniCPM-V

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MINICPM_V_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINICPM_V_ENDPOINT = _val
        break
_MINICPM_V_AVAILABLE = bool(_MINICPM_V_ENDPOINT)
_MINICPM_V_IMPORT_ERROR = None if _MINICPM_V_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MiniCPM-V adapter"
)


_logger = logging.getLogger("oktimas.minicpm_v")


def is_minicpm_v_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINICPM_V_AVAILABLE


def minicpm_v_memory_add(text: str, namespace: str = "minicpm_v") -> str:
    """Store a note in the OKTIMAS memory layer under the MiniCPM-V namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def minicpm_v_memory_search(query: str, namespace: str = "minicpm_v", k: int = 3) -> list:
    """Search OKTIMAS memory for MiniCPM-V notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def minicpm_v_get_info() -> dict:
    """Return MiniCPM-V integration info for discovery/registry."""
    return {
        "name": "MiniCPM-V",
        "repo": "https://github.com/OpenBMB/MiniCPM-V",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINICPM_V_AVAILABLE,
        "load_error": _MINICPM_V_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_minicpm_v_available",
            "minicpm_v_memory_add",
            "minicpm_v_memory_search",
        ],
    }


__all__ = [
    "is_minicpm_v_available",
    "minicpm_v_memory_add",
    "minicpm_v_memory_search",
    "minicpm_v_get_info",
]

if _MINICPM_V_AVAILABLE:
    _logger.info("MiniCPM-V adapter configured")
else:
    _logger.debug("MiniCPM-V adapter not configured")
