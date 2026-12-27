"""jasp integration for OKTIMAS.

jasp (unverified) [1428] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jasp-stats/jasp-desktop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JASP_DESKTOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JASP_DESKTOP_ENDPOINT = _val
        break
_JASP_DESKTOP_AVAILABLE = bool(_JASP_DESKTOP_ENDPOINT)
_JASP_DESKTOP_IMPORT_ERROR = None if _JASP_DESKTOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jasp adapter"
)


_logger = logging.getLogger("oktimas.jasp_desktop")


def is_jasp_desktop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JASP_DESKTOP_AVAILABLE


def jasp_desktop_memory_add(text: str, namespace: str = "jasp_desktop") -> str:
    """Store a note in the OKTIMAS memory layer under the jasp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jasp_desktop_memory_search(query: str, namespace: str = "jasp_desktop", k: int = 3) -> list:
    """Search OKTIMAS memory for jasp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jasp_desktop_get_info() -> dict:
    """Return jasp integration info for discovery/registry."""
    return {
        "name": "jasp",
        "repo": "https://github.com/jasp-stats/jasp-desktop",
        "license": "unverified",
        "kind": "adapter",
        "available": _JASP_DESKTOP_AVAILABLE,
        "load_error": _JASP_DESKTOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jasp_desktop_available",
            "jasp_desktop_memory_add",
            "jasp_desktop_memory_search",
        ],
    }


__all__ = [
    "is_jasp_desktop_available",
    "jasp_desktop_memory_add",
    "jasp_desktop_memory_search",
    "jasp_desktop_get_info",
]

if _JASP_DESKTOP_AVAILABLE:
    _logger.info("jasp adapter configured")
else:
    _logger.debug("jasp adapter not configured")
