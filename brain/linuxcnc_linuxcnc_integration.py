"""LinuxCNC/linuxcnc integration for OKTIMAS.

LinuxCNC/linuxcnc (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LinuxCNC/linuxcnc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINUXCNC_LINUXCNC_URL',)
_LINUXCNC_LINUXCNC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINUXCNC_LINUXCNC_ENDPOINT = _val
        break
_LINUXCNC_LINUXCNC_AVAILABLE = bool(_LINUXCNC_LINUXCNC_ENDPOINT)
_LINUXCNC_LINUXCNC_IMPORT_ERROR = None if _LINUXCNC_LINUXCNC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LinuxCNC/linuxcnc adapter"
)


_logger = logging.getLogger("oktimas.linuxcnc_linuxcnc")


def is_linuxcnc_linuxcnc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINUXCNC_LINUXCNC_AVAILABLE


def linuxcnc_linuxcnc_memory_add(text: str, namespace: str = "linuxcnc_linuxcnc") -> str:
    """Store a note in the OKTIMAS memory layer under the LinuxCNC/linuxcnc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def linuxcnc_linuxcnc_memory_search(query: str, namespace: str = "linuxcnc_linuxcnc", k: int = 3) -> list:
    """Search OKTIMAS memory for LinuxCNC/linuxcnc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def linuxcnc_linuxcnc_get_info() -> dict:
    """Return LinuxCNC/linuxcnc integration info for discovery/registry."""
    return {
        "name": "LinuxCNC/linuxcnc",
        "repo": "https://github.com/LinuxCNC/linuxcnc",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINUXCNC_LINUXCNC_AVAILABLE,
        "load_error": _LINUXCNC_LINUXCNC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_linuxcnc_linuxcnc_available",
            "linuxcnc_linuxcnc_memory_add",
            "linuxcnc_linuxcnc_memory_search",
        ],
    }


__all__ = [
    "is_linuxcnc_linuxcnc_available",
    "linuxcnc_linuxcnc_memory_add",
    "linuxcnc_linuxcnc_memory_search",
    "linuxcnc_linuxcnc_get_info",
]

if _LINUXCNC_LINUXCNC_AVAILABLE:
    _logger.info("LinuxCNC/linuxcnc adapter configured")
else:
    _logger.debug("LinuxCNC/linuxcnc adapter not configured")
