"""OS-Atlas integration for OKTIMAS.

OS-Atlas (unverified) [2] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OS-Copilot/OS-Atlas

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OS_ATLAS_URL',)
_OS_ATLAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OS_ATLAS_ENDPOINT = _val
        break
_OS_ATLAS_AVAILABLE = bool(_OS_ATLAS_ENDPOINT)
_OS_ATLAS_IMPORT_ERROR = None if _OS_ATLAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OS-Atlas adapter"
)


_logger = logging.getLogger("oktimas.os_atlas")


def is_os_atlas_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OS_ATLAS_AVAILABLE


def os_atlas_memory_add(text: str, namespace: str = "os_atlas") -> str:
    """Store a note in the OKTIMAS memory layer under the OS-Atlas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def os_atlas_memory_search(query: str, namespace: str = "os_atlas", k: int = 3) -> list:
    """Search OKTIMAS memory for OS-Atlas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def os_atlas_get_info() -> dict:
    """Return OS-Atlas integration info for discovery/registry."""
    return {
        "name": "OS-Atlas",
        "repo": "https://github.com/OS-Copilot/OS-Atlas",
        "license": "unverified",
        "kind": "adapter",
        "available": _OS_ATLAS_AVAILABLE,
        "load_error": _OS_ATLAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_os_atlas_available",
            "os_atlas_memory_add",
            "os_atlas_memory_search",
        ],
    }


__all__ = [
    "is_os_atlas_available",
    "os_atlas_memory_add",
    "os_atlas_memory_search",
    "os_atlas_get_info",
]

if _OS_ATLAS_AVAILABLE:
    _logger.info("OS-Atlas adapter configured")
else:
    _logger.debug("OS-Atlas adapter not configured")
