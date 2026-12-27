"""ublue-os/bazzite integration for OKTIMAS.

ublue-os/bazzite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ublue-os/bazzite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UBLUE_OS_BAZZITE_URL',)
_UBLUE_OS_BAZZITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UBLUE_OS_BAZZITE_ENDPOINT = _val
        break
_UBLUE_OS_BAZZITE_AVAILABLE = bool(_UBLUE_OS_BAZZITE_ENDPOINT)
_UBLUE_OS_BAZZITE_IMPORT_ERROR = None if _UBLUE_OS_BAZZITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ublue-os/bazzite adapter"
)


_logger = logging.getLogger("oktimas.ublue_os_bazzite")


def is_ublue_os_bazzite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UBLUE_OS_BAZZITE_AVAILABLE


def ublue_os_bazzite_memory_add(text: str, namespace: str = "ublue_os_bazzite") -> str:
    """Store a note in the OKTIMAS memory layer under the ublue-os/bazzite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ublue_os_bazzite_memory_search(query: str, namespace: str = "ublue_os_bazzite", k: int = 3) -> list:
    """Search OKTIMAS memory for ublue-os/bazzite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ublue_os_bazzite_get_info() -> dict:
    """Return ublue-os/bazzite integration info for discovery/registry."""
    return {
        "name": "ublue-os/bazzite",
        "repo": "https://github.com/ublue-os/bazzite",
        "license": "unverified",
        "kind": "adapter",
        "available": _UBLUE_OS_BAZZITE_AVAILABLE,
        "load_error": _UBLUE_OS_BAZZITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ublue_os_bazzite_available",
            "ublue_os_bazzite_memory_add",
            "ublue_os_bazzite_memory_search",
        ],
    }


__all__ = [
    "is_ublue_os_bazzite_available",
    "ublue_os_bazzite_memory_add",
    "ublue_os_bazzite_memory_search",
    "ublue_os_bazzite_get_info",
]

if _UBLUE_OS_BAZZITE_AVAILABLE:
    _logger.info("ublue-os/bazzite adapter configured")
else:
    _logger.debug("ublue-os/bazzite adapter not configured")
