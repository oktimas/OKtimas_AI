"""dsh-desktop integration for OKTIMAS.

dsh-desktop (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dataelement/dsh-desktop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSH_DESKTOP_URL',)
_DSH_DESKTOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSH_DESKTOP_ENDPOINT = _val
        break
_DSH_DESKTOP_AVAILABLE = bool(_DSH_DESKTOP_ENDPOINT)
_DSH_DESKTOP_IMPORT_ERROR = None if _DSH_DESKTOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dsh-desktop adapter"
)


_logger = logging.getLogger("oktimas.dsh_desktop")


def is_dsh_desktop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSH_DESKTOP_AVAILABLE


def dsh_desktop_memory_add(text: str, namespace: str = "dsh_desktop") -> str:
    """Store a note in the OKTIMAS memory layer under the dsh-desktop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dsh_desktop_memory_search(query: str, namespace: str = "dsh_desktop", k: int = 3) -> list:
    """Search OKTIMAS memory for dsh-desktop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dsh_desktop_get_info() -> dict:
    """Return dsh-desktop integration info for discovery/registry."""
    return {
        "name": "dsh-desktop",
        "repo": "https://github.com/dataelement/dsh-desktop",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSH_DESKTOP_AVAILABLE,
        "load_error": _DSH_DESKTOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dsh_desktop_available",
            "dsh_desktop_memory_add",
            "dsh_desktop_memory_search",
        ],
    }


__all__ = [
    "is_dsh_desktop_available",
    "dsh_desktop_memory_add",
    "dsh_desktop_memory_search",
    "dsh_desktop_get_info",
]

if _DSH_DESKTOP_AVAILABLE:
    _logger.info("dsh-desktop adapter configured")
else:
    _logger.debug("dsh-desktop adapter not configured")
