"""DisTrO integration for OKTIMAS.

DisTrO (unverified) [402] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NousResearch/DisTrO

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DISTRO_URL',)
_DISTRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DISTRO_ENDPOINT = _val
        break
_DISTRO_AVAILABLE = bool(_DISTRO_ENDPOINT)
_DISTRO_IMPORT_ERROR = None if _DISTRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DisTrO adapter"
)


_logger = logging.getLogger("oktimas.distro")


def is_distro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DISTRO_AVAILABLE


def distro_memory_add(text: str, namespace: str = "distro") -> str:
    """Store a note in the OKTIMAS memory layer under the DisTrO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def distro_memory_search(query: str, namespace: str = "distro", k: int = 3) -> list:
    """Search OKTIMAS memory for DisTrO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def distro_get_info() -> dict:
    """Return DisTrO integration info for discovery/registry."""
    return {
        "name": "DisTrO",
        "repo": "https://github.com/NousResearch/DisTrO",
        "license": "unverified",
        "kind": "adapter",
        "available": _DISTRO_AVAILABLE,
        "load_error": _DISTRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_distro_available",
            "distro_memory_add",
            "distro_memory_search",
        ],
    }


__all__ = [
    "is_distro_available",
    "distro_memory_add",
    "distro_memory_search",
    "distro_get_info",
]

if _DISTRO_AVAILABLE:
    _logger.info("DisTrO adapter configured")
else:
    _logger.debug("DisTrO adapter not configured")
