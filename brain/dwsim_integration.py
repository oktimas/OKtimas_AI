"""DanWBR/dwsim integration for OKTIMAS.

DanWBR/dwsim (unverified) [1257] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DanWBR/dwsim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DWSIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DWSIM_ENDPOINT = _val
        break
_DWSIM_AVAILABLE = bool(_DWSIM_ENDPOINT)
_DWSIM_IMPORT_ERROR = None if _DWSIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DanWBR/dwsim adapter"
)


_logger = logging.getLogger("oktimas.dwsim")


def is_dwsim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DWSIM_AVAILABLE


def dwsim_memory_add(text: str, namespace: str = "dwsim") -> str:
    """Store a note in the OKTIMAS memory layer under the DanWBR/dwsim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dwsim_memory_search(query: str, namespace: str = "dwsim", k: int = 3) -> list:
    """Search OKTIMAS memory for DanWBR/dwsim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dwsim_get_info() -> dict:
    """Return DanWBR/dwsim integration info for discovery/registry."""
    return {
        "name": "DanWBR/dwsim",
        "repo": "https://github.com/DanWBR/dwsim",
        "license": "unverified",
        "kind": "adapter",
        "available": _DWSIM_AVAILABLE,
        "load_error": _DWSIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dwsim_available",
            "dwsim_memory_add",
            "dwsim_memory_search",
        ],
    }


__all__ = [
    "is_dwsim_available",
    "dwsim_memory_add",
    "dwsim_memory_search",
    "dwsim_get_info",
]

if _DWSIM_AVAILABLE:
    _logger.info("DanWBR/dwsim adapter configured")
else:
    _logger.debug("DanWBR/dwsim adapter not configured")
